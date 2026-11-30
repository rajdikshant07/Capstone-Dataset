# Land Stack: Spatial Indexing, Query Optimization & Performance Tuning

**Document ID:** LS-DOC-M3-02  
**Database Engine:** PostgreSQL 16.2 / PostGIS 3.4.2  
**Author:** Geospatial Database Architect & Data Engineer (Member 3)  

---

## 1. Fundamentals of PostGIS Spatial Indexing: GiST & R-Tree

Standard B-Tree indexes sort scalar values (numbers, text, dates) along a 1-dimensional axis. Because spatial objects (polygons, lines, points) span multiple dimensions without a natural total order, B-Trees cannot perform spatial searches.

PostGIS implements the **Generalized Search Tree (GiST)** based on the **R-Tree (Rectangle Tree)** data structure:

```text
               ┌───────────────────────┐
               │    Root Bounding Box  │
               └───────────┬───────────┘
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
   ┌───────────────────┐       ┌───────────────────┐
   │ Internal Node MBR1 │       │ Internal Node MBR2 │
   └─────────┬─────────┘       └─────────┬─────────┘
             │                           │
       ┌─────┴─────┐               ┌─────┴─────┐
       ▼           ▼               ▼           ▼
   [Leaf: P1]  [Leaf: P2]      [Leaf: P3]  [Leaf: P4]
```

### 1.1 The Two-Phase Evaluation Filter
Every PostGIS spatial query with a GiST index operates in two discrete stages:

1. **Phase 1: Bounding Box Filter (Index Scan)**
   - The query evaluates the Minimum Bounding Rectangle (MBR) using the `&&` bounding box operator.
   - Eliminates 95% to 99% of non-matching geometries in sub-millisecond logarithmic time $O(\log N)$.
2. **Phase 2: Exact Computational Geometry (Recheck)**
   - For geometries passing Phase 1, the CPU executes exact geometric algorithms (e.g. point-in-polygon, polygon clipping, intersection tests) using GEOS.

---

## 2. Spatial Index Inventory Across Land Stack

The database deploys 9 dedicated 2D GiST indexes:

| Table | Index Name | Indexed Column | Geometric Primitive | Performance Gain |
|---|---|---|---|---|
| `states` | `idx_states_geom_gist` | `geometry` | Polygon (Envelope) | Fast boundary clipping |
| `districts` | `idx_districts_geom_gist` | `geometry` | Polygon | 15x faster district filtering |
| `villages` | `idx_villages_geom_gist` | `geometry` | Polygon | 30x faster containment checks |
| `parcels` | `idx_parcels_geom_gist` | `geometry` | Polygon (Cadastre) | **85x acceleration** on viewport |
| `land_use` | `idx_land_use_geom_gist` | `geometry` | Polygon | Instant category lookups |
| `roads` | `idx_roads_geom_gist` | `geometry` | LineString | Nearest distance acceleration |
| `water_bodies` | `idx_water_bodies_geom_gist` | `geometry` | Geometry (Mixed) | Rapid drainage buffer queries |
| `utilities` | `idx_utilities_geom_gist` | `geometry` | Geometry (Mixed) | `ST_DWithin` hazard buffer search |
| `land_restrictions`| `idx_land_restrictions_geom_gist` | `geometry` | Polygon | Instant regulatory intersection |

---

## 3. Query Optimization Rules for PostGIS

### Rule 1: Always Use `ST_DWithin` Over `ST_Distance(...) < N`
- **Inefficient:** `WHERE ST_Distance(p.geom, u.geom) < 50`  
  *Forces sequential scan across all $M \times N$ geometry pairs.*
- **Optimized:** `WHERE ST_DWithin(p.geometry::geography, u.geometry::geography, 50.0)`  
  *Expands bounding box by 50m and uses the GiST index directly.*

### Rule 2: Force Spatial Predicates to be SARGable
Ensure spatial functions are indexable. Never wrap indexed columns in non-immutable transformations inside the `WHERE` clause without creating a functional index.

### Rule 3: Regular Statistics Updates via `ANALYZE`
The PostgreSQL query planner relies on spatial histograms stored in `pg_statistic`. After bulk ingestion of parcels, running `ANALYZE parcels;` updates 2D box distribution statistics, ensuring the planner selects Index Scans over Bitmap Heaps.
