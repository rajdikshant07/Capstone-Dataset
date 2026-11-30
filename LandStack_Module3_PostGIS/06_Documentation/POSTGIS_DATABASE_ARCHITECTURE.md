# Land Stack: Enterprise Geospatial Database Architecture

**Document ID:** LS-DOC-M3-01  
**Project:** Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance  
**Capstone Specialization:** Report 3: Geospatial Database and Data Engineering  
**Author:** Geospatial Database Architect & Data Engineer (Member 3)  
**Database Engine:** PostgreSQL 16.2 with PostGIS 3.4.2 Spatial Extension  
**Status:** Approved for Production Freeze  

---

## 1. Executive Summary & Purpose

The **Land Stack** geospatial database acts as the single source of truth for land governance across participating Indian states (Maharashtra, Punjab, Gujarat). Traditional land records in India suffer from severe departmental silos—the Revenue Department manages the Record of Rights (RoR), the Survey & Settlement Department maintains paper cadastre maps, the Registration Department records deeds, municipal bodies track property taxes, and commercial banks maintain mortgage charges independently.

Module 3 integrates these fragmented registries into a unified, mathematically consistent **PostgreSQL 16 / PostGIS 3.4** enterprise database. It provides:
1. **Unified Schema:** 18 relational and spatial tables spanning 4 functional layers.
2. **Standardized Coordinate Reference Systems (CRS):** Native EPSG:4326 (WGS 84) interchange format with automatic transformation to UTM Zones 43N/44N (EPSG:32643/32644) for metric calculations and Web Mercator (EPSG:3857) for vector tiles.
3. **High-Performance Spatial Indexing:** 2D Generalized Search Tree (GiST) R-Tree indexing across all 9 geometry layers.
4. **Sub-50ms Query Performance:** 10 production spatial queries supporting single-window citizen search, utility hazard buffers, and bank mortgage due diligence.
5. **Microservice Vector Tile Pipeline:** Dynamic Mapbox Vector Tile (MVT) generation via `ST_AsMVT` and `pg_tileserv`.

---

## 2. Multi-Layer Database Architecture

The 18 tables of Land Stack are partitioned into four architectural tiers:

```text
┌────────────────────────────────────────────────────────────────────────┐
│                   LAYER 1: ADMINISTRATIVE HIERARCHY                     │
│   states (3)  ──►  districts (15)  ──►  villages (75)                  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│              LAYER 2: MASTER CADASTRE & IDENTIFICATION                  │
│   parcels (5,250)  ◄──►  ulpin_records (5,250)  ◄──►  survey_no (5,250) │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
      ┌─────────────────────────────┴─────────────────────────────┐
      ▼                                                           ▼
┌───────────────────────────────────────┐   ┌─────────────────────────────────────┐
│ LAYER 3: SPATIAL INFRASTRUCTURE       │   │ LAYER 4: DEPARTMENTAL REGISTRIES    │
│ - land_use (5,250 Polygon)            │   │ - ownership_records (6,748 rows)    │
│ - roads (375 LineString)              │   │ - ror_records (5,250 rows)          │
│ - water_bodies (105 Geometry)         │   │ - property_registration (2,500 rows)│
│ - utilities (900 Point/Line)          │   │ - property_tax (10,500 rows)        │
│ - land_restrictions (450 Polygon)     │   │ - mortgages_encumbrances (1,250)    │
│                                       │   │ - building_permits (950 rows)       │
│                                       │   │ - audit_history (3,500 rows)        │
└───────────────────────────────────────┘   └─────────────────────────────────────┘
```

---

## 3. Storage Modeling: Geometry vs Geography in PostGIS

One of the foundational architectural decisions in Land Stack is the deliberate distinction between PostGIS `geometry` and `geography`:

### 3.1 Planar Geometry (`geometry(Polygon, 4326)`)
- **Usage:** All base tables store spatial shapes in `geometry(..., 4326)`.
- **Reason:** Geometry types support the full suite of PostGIS topological operators (`ST_Intersection`, `ST_Difference`, `ST_Union`, `ST_SymDifference`, `ST_Within`), which are not fully implemented or are computationally expensive on spherical geography types.
- **Cartesian Assumptions:** Operations on `geometry(..., 4326)` treat coordinates as flat degrees on a Cartesian plane.

### 3.2 Geodetic Calculations via Geography Casting
- **Usage:** Whenever real-world metric distances (meters) or metric areas (square meters/hectares) are evaluated, geometries are cast to `geography`:
  ```sql
  -- Accurate metric distance on WGS 84 ellipsoid
  ST_DWithin(p.geometry::geography, u.geometry::geography, 50.0)
  
  -- True ellipsoidal surface area
  ST_Area(p.geometry::geography)
  ```
- **Architectural Advantage:** Avoids planar distortion while retaining full topological editing power.

---

## 4. Role-Based Access Control (RBAC) & Security

The database defines three enterprise roles enforcing the principle of least privilege:

| Role Name | Permissions | Intended Consumer |
|---|---|---|
| `landstack_admin` | Full DDL, DML, VACUUM, REINDEX, TRUNCATE | Database Administrator & Migration Scripts |
| `landstack_app` | `SELECT`, `INSERT`, `UPDATE`, `DELETE` on all tables; `USAGE` on sequences | Backend API Microservices (Member 4) |
| `landstack_viewer`| Read-Only `SELECT` on views and dynamic MVT functions | Vector Tile Server (`pg_tileserv`) & Frontend (Member 5) |

---

## 5. Temporal Mutation Auditing & Trigger Automation

Land governance requires an unalterable audit trail. The database attaches trigger `trg_parcels_mutation_audit` to table `parcels`. Any `UPDATE` or `DELETE` that alters boundary geometry, area, or status automatically generates an immutable audit record in `audit_history` capturing:
- `operation_type`: `MUTATION`, `UPDATE`, or `DELETE`
- `old_value`: Prior area, status, and centroid coordinates
- `new_value`: Revised area, status, and centroid coordinates
- `modified_by`: PostgreSQL `SESSION_USER`
- `timestamp`: System `CURRENT_TIMESTAMP`
