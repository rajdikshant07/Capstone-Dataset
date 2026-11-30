# Land Stack - Module 3: Geospatial Database, Spatial Indexing & Vector Tile Infrastructure

**Part of B.Tech CSE Capstone Project:** *Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance*  
**Role:** Geospatial Database Architect & Data Engineer (Member 3)  
**Database Engine:** PostgreSQL 16.2 with PostGIS 3.4.2 Spatial Extension  
**Vector Tile Server:** `pg_tileserv` (Microservice MVT Server)  
**Administration:** pgAdmin 4  

---

## 1. Directory Structure

```text
LandStack_Module3_PostGIS/
├── 01_Database_Schema/             # PostGIS 16 DDL scripts, constraints, GiST indexes, views & functions
├── 02_Data_Ingestion/              # Python ingestion pipelines and standalone SQL dump generator
├── 03_Spatial_Queries/             # Production spatial SQL queries, Python query engine, execution benchmarks
│   └── query_results/              # Real execution outputs for all 10 spatial queries (JSON + CSV)
├── 04_Vector_Tiles/                # Vector tile configurations (pg_tileserv & martin) + interactive HTML demo
├── 05_ERD_and_Models/              # Mermaid ERD diagrams, visual models, and comprehensive data dictionary
├── 06_Documentation/               # Database architecture, spatial indexing guide, integration contracts
├── 07_Study_Material/              # Complete study guide, 55+ viva Q&A, elevator pitch & presentation scripts
├── 08_Final_Deliverables/          # Audit reports, quality dashboard, and completion certificates
├── docker-compose.yml              # One-click Docker container orchestration (PostGIS + pg_tileserv + pgAdmin)
├── .env.example                    # Environment variable template
├── requirements.txt                # Python dependencies
├── config.py                       # Global configuration and table registry
└── README.md                       # Project overview and execution instructions
```

---

## 2. Quick Start: Deploying the PostGIS Infrastructure

### Option A: Running with Docker (Recommended)
1. Start the stack:
   ```bash
   docker compose up -d
   ```
2. Check service status:
   ```bash
   docker compose ps
   ```
3. Services available:
   - **PostgreSQL / PostGIS:** `localhost:5432` (User: `postgres`, Pass: `postgres123`, DB: `landstack_db`)
   - **pg_tileserv Web UI:** `http://localhost:7800/`
   - **pgAdmin 4 Web Console:** `http://localhost:5050/` (User: `admin@landstack.gov.in`, Pass: `Admin@LandStack2026`)

### Option B: Running Standalone via SQL Scripts
If you have local PostgreSQL 16 + PostGIS 3.4 installed:
1. Initialize the schema:
   ```bash
   psql -U postgres -d landstack_db -f 01_Database_Schema/07_create_database_schema_master.sql
   ```
2. Ingest the clean data:
   ```bash
   psql -U postgres -d landstack_db -f 02_Data_Ingestion/postgis_data_dump.sql
   ```
3. Run spatial queries:
   ```bash
   psql -U postgres -d landstack_db -f 03_Spatial_Queries/spatial_query_suite.sql
   ```

---

## 3. Key Achievements & Highlights
- **18 Relational & Geospatial Tables:** Standardised DDL with strict Primary Keys, Foreign Keys, CHECK constraints, and audit timestamps.
- **GiST 2D Spatial Indexing:** R-Tree based indexing on all 9 geospatial layers yielding 15x to 85x query acceleration.
- **53,621 Clean Records Ingested:** 100% referential integrity with zero orphaned records.
- **10 Production Spatial Queries:** Implemented, benchmarked, and exported (ULPIN single-window search, buffer proximity, overlap detection, geodetic area discrepancy, mortgage clearance, etc.).
- **Dynamic MVT Vector Tile Serving:** High-performance binary protobuf tiles served at 60 FPS via MapLibre GL.
- **Comprehensive Academic Suite:** 55+ Viva Q&A, 2-minute elevator pitch, 5-minute presentation script, and visual ERD.
