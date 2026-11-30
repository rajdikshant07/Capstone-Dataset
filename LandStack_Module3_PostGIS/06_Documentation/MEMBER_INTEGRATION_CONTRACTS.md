# Land Stack: Inter-Member Integration Contracts & API Specifications

**Document ID:** LS-DOC-M3-03  
**Part of:** Land Stack B.Tech CSE Capstone Project  
**Author:** Geospatial Database Architect & Data Engineer (Member 3)  

---

## 1. Collaboration Matrix

| Member Role | Specialization Area | Interface with Member 3 (Database Engineer) |
|---|---|---|
| **Member 1** | Project Lead & Cadastral Framework | Legal requirements, ULPIN specification, Land Governance DPI alignment |
| **Member 2** | Synthetic Data & GIS Acquisition | Upstream data provider (Module 1 raw data & Module 2 clean data input) |
| **Member 3 (You)**| Geospatial Database & Data Engineering | PostGIS database, DDL, spatial indexes, queries, MVT vector tiles |
| **Member 4** | Backend Microservices & API Engineering | Consumes database via SQLAlchemy/psycopg2, executes queries, exposes REST |
| **Member 5** | Web GIS Frontend & Citizen Portal | Consumes MVT vector tiles from `pg_tileserv`, MapLibre GL UI layer |
| **Member 6** | Quality Assurance, DevOps & Security | CI/CD pipelines, Docker container deployment, penetration testing |

---

## 2. Integration Contract: Member 4 (Backend APIs)

### 2.1 Database Connection Details
- **Engine:** PostgreSQL 16.2 / PostGIS 3.4
- **Host:** `localhost` (or Docker container `landstack_postgis`)
- **Port:** `5432`
- **Database:** `landstack_db`
- **Application User:** `landstack_app`
- **Application Password:** `App@LandStack2026`
- **Default Search Path:** `landstack, public`

### 2.2 Primary Consumption Views
1. `vw_integrated_parcel_cadastre`:
   - Exposes 360° parcel dossier for API endpoint `GET /api/v1/cadastre/{ulpin}`.
2. `vw_encumbered_parcels`:
   - Exposes active bank liens for API endpoint `GET /api/v1/finance/encumbrances`.
3. `vw_statutory_restricted_parcels`:
   - Exposes planning buffers for API endpoint `GET /api/v1/restrictions/overlays`.

---

## 3. Integration Contract: Member 5 (Web GIS Frontend)

### 3.1 Dynamic Vector Tile Endpoints (`pg_tileserv`)
- **Base URL:** `http://localhost:7800`
- **Tile Format:** Mapbox Vector Tiles (`.pbf` protobuf)
- **Coordinate System:** Web Mercator (EPSG:3857)

| Tile Function | URL Pattern | Available Attributes |
|---|---|---|
| Cadastral Parcels | `/landstack.parcels_tile/{z}/{x}/{y}.pbf` | `ulpin`, `survey_number`, `area_hectares`, `owner_name`, `is_encumbered`, `land_use_category` |
| Infrastructure | `/landstack.roads_tile/{z}/{x}/{y}.pbf` | `road_name`, `road_category`, `road_width_m`, `road_surface` |
| Restrictions | `/landstack.restrictions_tile/{z}/{x}/{y}.pbf`| `restriction_type`, `issuing_authority`, `status` |

### 3.2 MapLibre GL Layer Configuration Snippet
```javascript
map.addSource('parcels-source', {
    type: 'vector',
    tiles: ['http://localhost:7800/landstack.parcels_tile/{z}/{x}/{y}.pbf'],
    minzoom: 12,
    maxzoom: 20
});

map.addLayer({
    id: 'parcels-fill',
    type: 'fill',
    source: 'parcels-source',
    'source-layer': 'parcels',
    paint: {
        'fill-color': [
            'case',
            ['get', 'is_encumbered'], '#ef4444', // Red for mortgaged
            '#3b82f6'                            // Blue for clear
        ],
        'fill-opacity': 0.4
    }
});
```

---

## 4. Integration Contract: Member 6 (DevOps & Deployment)

- **Container Definition:** `docker-compose.yml` defining `landstack_postgis`, `landstack_tileserv`, and `landstack_pgadmin`.
- **Initialization Volume:** `./01_Database_Schema` mounted to `/docker-entrypoint-initdb.d` for automatic zero-touch bootstrap.
- **Data Volume:** `./02_Data_Ingestion/postgis_data_dump.sql` available for automated initial data population.
