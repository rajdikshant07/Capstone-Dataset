# Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance

**Final-Year B.Tech Computer Science and Engineering Capstone Project**  
**Role:** Geospatial Database Architect & Data Engineer (Member 3)  
**Author:** Dikshant Raj ([@rajdikshant07](https://github.com/rajdikshant07))  
**Report Specialization:** Report 3 – Full-Stack Geospatial Database and Data Engineering  

---

## 🏛️ Project Overview

**Land Stack** is a unified geospatial Digital Public Infrastructure (DPI) designed to overcome severe inter-departmental fragmentation in Indian land governance across **Maharashtra**, **Punjab**, and **Gujarat**. By establishing a single source of truth grounded in the **Unique Land Parcel Identification Number (ULPIN)**, the platform integrates:
- Cadastral Parcel Polygons & Survey Boundaries (Survey & Settlement Dept)
- Record of Rights (RoR / 7/12 / Jamabandi / 8A) (Revenue Dept)
- Property Registrations & Title Deeds (Sub-Registrar / IGR)
- Municipal Property Tax Assessments & Arrears (Urban Local Bodies)
- Bank Mortgage Liens & Financial Charges (Financial Institutions)
- Building Permits & Statutory Land Restrictions (Town Planning & Environment)

---

## 📂 Architecture & Module Breakdown

This repository contains the complete engineering deliverables for **Member 3**, organized into three sequential modules:

```text
MyRole/
├── LandStack_Module1/               # Module 1: Raw Synthetic Datasets & Generation Scripts
├── MODULE_1_FREEZE/                 # Module 1 Frozen Release (53,621 records, SHA-256 verified)
├── LandStack_Module2_ETL/           # Module 2: 13-Stage Automated ETL, Data Cleaning & Validation
├── LandStack_Module3_PostGIS/       # Module 3: PostGIS 16 Database, GiST Indexes, Vector Tiles, ERD & Viva Suite
│   ├── 01_Database_Schema/          # PostgreSQL 16 + PostGIS 3.4 DDL scripts & constraints
│   ├── 02_Data_Ingestion/           # Standalone SQL dump (19.26 MB) & Python ingestion engine
│   ├── 03_Spatial_Queries/          # 10 production spatial SQL queries benchmarked at 29.84 ms
│   ├── 04_Vector_Tiles/             # pg_tileserv configuration & interactive web cadastre viewer
│   ├── 05_ERD_and_Models/           # Mermaid ERD diagrams, visual architecture PNG & 271-col Data Dictionary
│   ├── 06_Documentation/            # Technical architecture, spatial indexing guide & team API contracts
│   ├── 07_Study_Material/           # Comprehensive study guide, 55+ Viva Q&A & presentation scripts
│   └── 08_Final_Deliverables/       # Audit reports, quality Excel dashboard & release archives
├── docker-compose.yml               # PostGIS 16 + pg_tileserv + pgAdmin container orchestration
├── FREEZE_NOTES.md                  # Module 1 freeze documentation
├── MODULE_1_FINAL_AUDIT.md          # Module 1 audit report
└── README.md                        # Master repository documentation
```

---

## ⚡ Technical Metrics

| Metric | Verified Value |
|---|---|
| **Database Engine** | PostgreSQL 16.2 with PostGIS 3.4.2 Spatial Extension |
| **Vector Tile Microservice** | `pg_tileserv` (Mapbox Vector Tiles - MVT via `ST_AsMVT`) |
| **Total Ingested Records** | **53,621 clean records** across 18 tables |
| **Geospatial Geometries** | **12,423 spatial geometries** (Polygons, LineStrings, Points) |
| **Coordinate Reference Systems** | Native EPSG:4326 (WGS 84), projected UTM Zone 43N (EPSG:32643), Web Mercator (EPSG:3857) |
| **Spatial Indexes** | **9 dedicated 2D GiST (R-Tree)** indexes |
| **Spatial Query Latency** | **29.84 milliseconds** (average across 10 production spatial queries) |
| **Referential Integrity** | **100.0%** (0 orphaned foreign keys) |
| **Topology & Geometry Validity**| **100.0% OGC compliant** (`ST_IsValid = TRUE` across all polygons) |

---

## 🚀 Quick Start: Running the Spatial Database

### Option 1: Docker Compose (Recommended)
```bash
cd LandStack_Module3_PostGIS
docker compose up -d
```
Services available:
- **PostgreSQL / PostGIS:** `localhost:5432` (User: `postgres`, DB: `landstack_db`)
- **pg_tileserv Vector Tiles:** `http://localhost:7800/`
- **pgAdmin 4 Web Console:** `http://localhost:5050/`

### Option 2: Standalone SQL Ingestion
```bash
# 1. Initialize schema
psql -U postgres -d landstack_db -f LandStack_Module3_PostGIS/01_Database_Schema/07_create_database_schema_master.sql

# 2. Ingest 53,621 clean records
psql -U postgres -d landstack_db -f LandStack_Module3_PostGIS/02_Data_Ingestion/postgis_data_dump.sql
```

### Option 3: Interactive Cadastre Demo
Double-click [`LandStack_Module3_PostGIS/04_Vector_Tiles/vector_tile_demo.html`](LandStack_Module3_PostGIS/04_Vector_Tiles/vector_tile_demo.html) to open the interactive map viewer in any browser.

---

## 📜 Academic Evaluation & Viva Voce Suite
- **Complete Study Guide:** [`LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_COMPLETE_STUDY_GUIDE.md`](LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_COMPLETE_STUDY_GUIDE.md)
- **55+ Viva Q&A:** [`LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_VIVA_QUESTIONS_AND_ANSWERS.md`](LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_VIVA_QUESTIONS_AND_ANSWERS.md)
- **2-Minute Pitch & Presentation Script:** [`LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_REVISION_NOTES.md`](LandStack_Module3_PostGIS/07_Study_Material/MODULE_3_REVISION_NOTES.md)
- **Final Audit Report:** [`LandStack_Module3_PostGIS/08_Final_Deliverables/MODULE_3_FINAL_AUDIT.md`](LandStack_Module3_PostGIS/08_Final_Deliverables/MODULE_3_FINAL_AUDIT.md)

---

## 📄 Licence & Provenance
Developed as part of the final-year B.Tech Computer Science and Engineering Capstone project. All personal identities, tax amounts, and ownership records are simulated synthetic public data designed for research and public infrastructure demonstration.
