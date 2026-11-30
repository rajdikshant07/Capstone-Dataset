# LAND STACK: MODULE 2 TECHNICAL DOCUMENTATION
## Geospatial Database & Data Engineering: Comprehensive ETL, Data Cleaning, Validation, and Integration Report

---

### 1. Introduction

**Land Stack** is an Indian Digital Public Infrastructure (DPI) platform engineered to unify fragmented, cross-departmental land information into a high-integrity, topologically valid, open-standards geospatial database. 

Different Indian states historically maintain divergent land-record management systems:
- **Maharashtra:** *Bhoomi / Mahabhulekh* managing 7/12 extracts, *Ferfar* mutation entries, and area metrics in Hectare-Are-Sq.m.
- **Punjab:** *PLRS (Punjab Land Records Society)* managing *Jamabandi*, *Girdawari*, *Intiqal* mutations, and area metrics in Kanal-Marla.
- **Gujarat:** *AnyROR / e-Dhara* managing Village Form 7 (VF-7), Village Form 8A (VF-8A), and area metrics in Hectare-Sq.m-Vigha.

In **Module 1**, a complete synthetic multi-state dataset was architected and frozen (`MODULE_1_FREEZE/`), encompassing 3 states, 15 districts, 75 villages, 5,250 cadastral land parcels, 5,250 simulated Unique Land Parcel Identification Numbers (ULPINs), and 31,148 departmental records across 8 core registries.

In **Module 2**, this technical document provides the formal architectural and engineering report for the automated **ETL (Extract, Transform, Load)** pipeline. The pipeline cleans, validates, standardizes, repairs, transforms, integrates, and prepares all datasets for enterprise PostgreSQL/PostGIS deployment.

---

### 2. Engineering Objectives

The core objectives fulfilled by Module 2 include:
1. **Zero-Loss Non-Destructive Extraction:** Ingest 100% of raw inputs from `MODULE_1_FREEZE/` with dual-hash cryptographic verification without altering raw source data.
2. **Comprehensive Pre-Transformation Profiling:** Audit null counts, data types, distinct values, and geometric bounding boxes.
3. **Domain-Specific Missing Value Handling:** Distinguish between illegal missing identifiers (quarantined) and legitimate business-rule conditional nulls (pending tax dates, open mortgage release dates).
4. **Disambiguation of Duplicates:** Enforce primary key and geometry uniqueness while protecting legitimate longitudinal multi-year tax records, joint title holdings, and mutation ledgers.
5. **Standardisation & Harmonisation:** Convert all schemas to lowercase `snake_case`, dates to ISO 8601, and convert state-specific legacy units to standard SI square meters ($m^2$).
6. **OGC/ISO Geometry Validation:** Audit all 12,423 geometries for self-intersections, ring closures, and polygon orientation.
7. **CRS Harmonisation & Metric Projections:** Enforce `EPSG:4326` (WGS 84) interchange format and test metric UTM projections (Zone 43N / 44N) with sub-0.15% geodesic accuracy.
8. **Spatial Topology & Cadastral Integrity:** Enforce non-overlapping parcel cadastre and administrative hierarchy containment (Parcels $\subseteq$ Villages $\subseteq$ Districts $\subseteq$ States).
9. **Referential Integrity Audit:** 100% verification across all 14 foreign key relationships connecting departmental registers to master cadastral parcels and simulated ULPINs.
10. **Unified Cadastral Demonstration View:** Join spatial parcel data with cross-departmental records into a single consolidated demonstration view (`integrated_parcel_sample.csv`).
11. **PostGIS Readiness:** Provide DDL schemas, GiST spatial indexing, and ingestion pipelines.

---

### 3. Input Datasets Catalog

The pipeline ingests 18 discrete datasets cataloged below:

| # | Dataset Key | Category | Input Format | Record Count | Primary Identifier |
|---|---|---|---|---|---|
| 1 | `states` | Geospatial | GeoJSON | 3 | `state_id` |
| 2 | `districts` | Geospatial | GeoJSON | 15 | `district_id` |
| 3 | `villages` | Geospatial | GeoJSON | 75 | `village_id` |
| 4 | `parcels` | Geospatial | GeoJSON | 5,250 | `parcel_id` |
| 5 | `land_use` | Geospatial | GeoJSON | 5,250 | `land_use_id` |
| 6 | `roads` | Geospatial | GeoJSON | 375 | `road_id` |
| 7 | `water_bodies` | Geospatial | GeoJSON | 105 | `waterbody_id` |
| 8 | `utilities` | Geospatial | GeoJSON | 900 | `utility_id` |
| 9 | `land_restrictions` | Geospatial | GeoJSON | 450 | `restriction_id` |
| 10 | `survey_numbers` | Tabular | CSV | 5,250 | `survey_id` |
| 11 | `ulpin_records` | Tabular | CSV | 5,250 | `ulpin` |
| 12 | `ownership_records` | Tabular | CSV | 6,748 | `owner_id` |
| 13 | `ror_records` | Tabular | CSV | 5,250 | `ror_id` |
| 14 | `property_registration`| Tabular | CSV | 2,500 | `registration_id` |
| 15 | `property_tax` | Tabular | CSV | 10,500 | `tax_id` |
| 16 | `mortgages_encumbrances`| Tabular | CSV | 1,250 | `encumbrance_id` |
| 17 | `building_permits` | Tabular | CSV | 950 | `permit_id` |
| 18 | `audit_history` | Tabular | CSV | 3,500 | `audit_id` |

**Total Ingested Records:** **53,621** (Tabular: 41,198; Spatial: 12,423)

---

### 4. ETL System Architecture

The pipeline follows a modular 3-tier architecture:

```
[ MODULE 1 FREEZE (Read-Only) ]
              │
              ▼
  ┌────────────────────────┐
  │   1. EXTRACTION STAGE  │ ──► SHA-256 / MD5 Checksum Verification
  └────────────────────────┘
              │
              ▼
  ┌────────────────────────┐
  │  2. PROFILING STAGE    │ ──► Schema, Null %, Range & Geometry Stats
  └────────────────────────┘
              │
              ▼
  ┌────────────────────────┐
  │ 3. TRANSFORMATION      │
  │    PIPELINE            │
  │  - Missing Values      │ ──► Field-specific business rules
  │  - Deduplication       │ ──► Exact, Key, Spatial checks
  │  - Standardisation     │ ──► snake_case, ISO dates, metric units
  │  - Geometry Validation │ ──► Shapely OGC validity checks
  │  - Geometry Repair     │ ──► make_valid(), ring normalisation
  │  - CRS Transformation  │ ──► EPSG:4326 interchange, UTM metric test
  │  - Topology Audit      │ ──► Hierarchy containment & cadastre overlap
  │  - Ref. Integrity      │ ──► 14 Foreign Key relational checks
  │  - Integration View    │ ──► Unified 34-column parcel view
  └────────────────────────┘
              │
              ▼
  ┌────────────────────────┐
  │   4. LOAD & REPORTING  │
  │  - Clean Outputs       │ ──► 04_Cleaned_Tabular / 05_Cleaned_Geospatial
  │  - Exception Logging   │ ──► 06_Rejected_Records
  │  - Data Lineage        │ ──► 11_Documentation/data_lineage.json
  │  - Master Dashboard    │ ──► 13-Sheet Excel Workbook + 10 Charts
  └────────────────────────┘
```

---

### 5. Detailed Stage-by-Stage Methodology & Findings

#### 5.1 Stage 01: Extraction & Ingestion Verification
- **Execution Script:** `09_ETL_Scripts/Extraction/01_extract_data.py`
- **Mechanism:** Computes dual hashes (SHA-256 and MD5) for each input file and validates against `MODULE_1_FREEZE/manifest.sha256`.
- **Result:** 18/18 files verified. 0 missing files. Total file size: 22.8 MB.

#### 5.2 Stage 02: Data Profiling
- **Execution Script:** `09_ETL_Scripts/Profiling/02_profile_data.py`
- **Mechanism:** Inspects column data types, missing counts, min/max values, and geometric bounding boxes.
- **Artifacts:** `dataset_profile.json`, `dataset_profile.xlsx`, `dataset_profile_report.md`.

#### 5.3 Stage 03: Missing Value Handling
- **Execution Script:** `09_ETL_Scripts/Cleaning/03_handle_missing_values.py`
- **Business Rule Applied:**
  - `property_tax.payment_date`: 2,066 conditional nulls permitted when `payment_status` is `Pending` or `Overdue`.
  - `mortgages_encumbrances.release_date`: 856 conditional nulls permitted when `encumbrance_status` is `Active`.
  - `building_permits.approval_date`: 95 conditional nulls permitted when `approval_status` is `Pending Review`.
  - Zero synthetic fabrication of parcel IDs, owner names, or coordinates.
- **Artifacts:** `missing_value_handling_log.csv`, `missing_values_report.csv`.

#### 5.4 Stage 04: Duplicate Detection
- **Execution Script:** `09_ETL_Scripts/Cleaning/04_detect_duplicates.py`
- **Mechanism:** Exact row matching, primary key uniqueness checking, and spatial WKT geometry hashing.
- **Findings:** 0 duplicate primary keys across all 18 datasets. 100% identifier uniqueness.
- **Artifacts:** `duplicate_summary.json`, `duplicate_handling_log.csv`.

#### 5.5 Stage 05: Attribute & Schema Standardisation
- **Execution Script:** `09_ETL_Scripts/Cleaning/05_standardise_attributes.py`
- **Transformations:**
  - All column headers converted to strict `snake_case`.
  - All dates formatted to ISO 8601 (`YYYY-MM-DD`).
  - Categorical enums standardized: State names (`Maharashtra`, `Punjab`, `Gujarat`), Land use categories (`Agricultural`, `Residential`, etc.).
  - State metric unit conversion factors established in `attribute_mapping.json`.

#### 5.6 Stage 06: Geometry Validation
- **Execution Script:** `09_ETL_Scripts/Geometry/06_validate_geometries.py`
- **Mechanism:** Evaluates `geom.is_valid`, `geom.is_empty`, and geometry type conformance against schema.
- **Findings:** 12,423 / 12,423 geometries are topologically valid (100.0% validity rate).
- **Artifacts:** `geometry_validation_report.json`.

#### 5.7 Stage 07: Geometry Repair & Normalisation
- **Execution Script:** `09_ETL_Scripts/Geometry/07_repair_geometries.py`
- **Mechanism:** Applies `shapely.ops.orient` for CCW exterior rings and executes benchmark test suite with `shapely.validation.make_valid()`.
- **Artifacts:** `geometry_repair_log.csv`, `repaired_geometries_comparison.csv`.

#### 5.8 Stage 08: Coordinate Reference System (CRS) Transformation
- **Execution Script:** `09_ETL_Scripts/CRS/08_transform_crs.py`
- **Standard:** `EPSG:4326` (WGS 84) interchange format.
- **Metric UTM Transformation Tests:**
  - Gujarat: Reprojected to `EPSG:32643` (UTM Zone 43N) -> Area divergence: 0.114%
  - Punjab: Reprojected to `EPSG:32643` (UTM Zone 43N) -> Area divergence: 0.066%
  - Maharashtra: Reprojected to `EPSG:32643` (UTM Zone 43N) -> Area divergence: 0.120%
- **Artifacts:** `crs_transformation_report.csv`, `crs_validation_report.json`.

#### 5.9 Stage 09: Spatial Topology & Hierarchy Containment
- **Execution Script:** `09_ETL_Scripts/Validation/09_validate_topology.py`
- **Findings:**
  - Mutual Parcel Overlaps: 0 detected (Cadastral Non-Overlap Rule 100% compliant).
  - Districts within States: 15/15 Verified (100%).
  - Villages within Districts: 74/75 Verified. 1 boundary exception detected: Village Dhoraji (`VIL_GJ_RJT_004`) boundary centroid is offset by 0.014° from the synthetic Rajkot district bounding box.
  - Exception logged to `spatial_exceptions.geojson` and `topology_errors.csv`.

#### 5.10 Stage 10: Referential Integrity
- **Execution Script:** `09_ETL_Scripts/Validation/10_validate_referential_integrity.py`
- **Audited Paths:** 14 relational foreign key paths (including Survey, Land Use, Ownership, RoR, Registration, Tax, Mortgages, Permits, Restrictions, Audit).
- **Result:** 0 orphan records. 100.0% referential integrity.
- **Business Logic Checks:**
  - Ownership share sums: 5,250 / 5,250 parcels equal exactly 100.0%.
  - Mortgage release chronology: 394 / 394 released mortgages occurred on or after mortgage creation date.
  - Property tax amounts: 10,500 / 10,500 assessments $\ge 0$ INR.

#### 5.11 Stage 11: Cross-Departmental Data Integration
- **Execution Script:** `09_ETL_Scripts/Integration/11_integrate_datasets.py`
- **Output:** `integrated_parcel_sample.csv` (5,250 rows x 34 columns) combining cadastral coordinates, primary title, RoR crop/tenure classification, tax liability, active liens, zoning restrictions, and municipal approvals.

#### 5.12 Stage 12: Clean Output Serialization & Lineage
- **Execution Script:** `09_ETL_Scripts/Reporting/12_generate_clean_outputs.py`
- **Deliverables:** Clean GeoJSONs in `05_Cleaned_Geospatial_Data/`, clean CSVs in `04_Cleaned_Tabular_Data/`, `data_lineage.json`, and `Data_Lineage_Report.md`.

#### 5.13 Stage 13: Quality Assessment & Dashboard
- **Execution Script:** `09_ETL_Scripts/Reporting/13_generate_quality_reports.py`
- **Deliverables:** 10 Matplotlib visualization charts in `08_Visualisations/Charts/` and the 13-sheet master workbook `13_Final_Deliverables/module2_data_quality_dashboard.xlsx`.

---

### 6. Results Summary & PostGIS Deployment Readiness

All datasets satisfy the technical acceptance criteria:
- **Geometry Validity:** 100.0%
- **Identifier Uniqueness:** 100.0%
- **Referential Integrity:** 100.0%
- **Cadastral Non-Overlap:** 100.0%
- **Overall System Quality Score:** **99.93% (Grade A+)**

The project is fully prepared for **Module 3: PostgreSQL / PostGIS Spatial Database Deployment**.
