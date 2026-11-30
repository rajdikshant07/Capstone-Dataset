# Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
## Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration

---

### 1. Executive Overview

**Land Stack** is an India-wide integrated digital public infrastructure (DPI) platform designed to unify scattered land governance data from distinct administrative silos into a single, topologically sound, standards-compliant geospatial database.

This repository contains the complete implementation of **Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration** under *Report 3: Geospatial Database and Data Engineering* for a final-year B.Tech Computer Science and Engineering Capstone Project.

Module 2 takes the 100% synthetic, frozen cadastral and departmental datasets generated in Module 1 (covering Maharashtra, Punjab, and Gujarat across 15 districts, 75 villages, and 5,250 land parcels) and subjects them to an automated, end-to-end data engineering pipeline.

---

### 2. Module 2 Engineering Objectives

1. **Extraction & Ingestion Verification:** Non-destructively discover and ingest all 18 core datasets from `MODULE_1_FREEZE/` with dual-hash (SHA-256 and MD5) integrity checks.
2. **Comprehensive Profiling:** Statistical, schema, missing-value, and geometric profiling across all 53,621 records and 12,423 geometries.
3. **Field-Specific Missing Value Handling:** Preserve legitimate domain-specific conditional nulls (tax payment dates for pending assessments, mortgage release dates for active encumbrances) while strictly prohibiting synthetic fabrication of identifiers or coordinates.
4. **Multi-Dimensional Duplicate Detection:** Rigorous screening across exact attributes, primary keys, and spatial geometries while protecting legitimate longitudinal records (multi-year tax assessments, joint ownership shares, sequential mutation logs).
5. **Standardisation & Harmonisation:** Enforce strict lowercase `snake_case` column naming, ISO 8601 timestamps, categorical enumeration standardisation, and SI metric conversions ($m^2$) for state-specific legacy units (Hectare-Are, Kanal-Marla, Vigha).
6. **Geometry Validation & Repair:** Audit all spatial geometries against OGC/ISO specifications using Shapely and GeoPandas. Perform polygon normalisation (CCW exterior rings, CW interior rings) and automated repair benchmarking.
7. **Coordinate Reference System (CRS) Transformation:** Audit interchange CRS compliance (`EPSG:4326` WGS 84) and evaluate state-specific metric UTM projections (Zone 43N / 44N) with sub-0.15% geodesic metric alignment.
8. **Spatial Topology & Cadastral Containment:** Enforce the zero-tolerance cadastral non-overlap rule ($0.0$ mutual parcel overlaps) and hierarchical administrative containment (Parcels $\subseteq$ Villages $\subseteq$ Districts $\subseteq$ States). Quarantined boundary anomalies are flagged in an exception register.
9. **Referential Integrity Audit:** 100% verification across all 14 foreign key relationships connecting departmental registers to master cadastral parcels and simulated ULPINs.
10. **Unified Data Integration:** Generate a 34-column consolidated denormalised view linking spatial cadastre to land use, primary title, RoR classification, property tax, active mortgages, statutory restrictions, and municipal building permits.
11. **Automated Master Orchestration:** Single-command execution via `python run_etl.py` with stage-by-stage timing, exception logging, and multi-sheet dashboard generation.
12. **Academic Defense Preparation:** Complete educational study materials, 50+ viva questions, line-by-line code explanations, and presentation scripts.

---

### 3. Repository Folder Structure

```
LandStack_Module2_ETL/
├── README.md                                  # Repository overview and instructions
├── requirements.txt                           # Python dependencies
├── config.py                                  # Centralized configuration and path registry
├── run_etl.py                                 # Master pipeline orchestrator CLI
│
├── 01_Raw_Data/
│   └── Reference_to_Module1_Freeze.md         # Read-only freeze policy and source register
│
├── 02_Extracted_Data/
│   ├── Extraction_Summary/                    # extraction_summary.json, extracted_manifest.csv
│   └── Source_Metadata/                       # source_metadata.json
│
├── 03_Profiled_Data/
│   ├── Dataset_Profiles/                      # Individual JSON profile per dataset
│   └── Profiling_Reports/                     # dataset_profile.json, dataset_profile.xlsx, dataset_profile_report.md
│
├── 04_Cleaned_Tabular_Data/
│   ├── Ownership/                             # ownership_records.csv
│   ├── RoR/                                   # record_of_rights.csv
│   ├── Registration/                          # property_registration.csv
│   ├── Property_Tax/                          # property_tax.csv
│   ├── Mortgages/                             # mortgages_encumbrances.csv
│   ├── Building_Permits/                      # building_permits.csv
│   ├── Audit_History/                         # audit_history.csv
│   └── ULPIN/                                 # simulated_ulpins.csv, survey_numbers.csv
│
├── 05_Cleaned_Geospatial_Data/
│   ├── Administrative_Geography/              # states.geojson, districts.geojson, villages.geojson
│   ├── Parcels/                               # parcels.geojson
│   ├── Land_Use/                              # land_use.geojson, land_use.csv
│   ├── Roads/                                 # roads.geojson
│   ├── Water_Bodies/                          # water_bodies.geojson
│   ├── Utilities/                             # utilities.geojson
│   └── Land_Restrictions/                     # land_restrictions.geojson, land_restrictions.csv
│
├── 06_Rejected_Records/
│   ├── Missing_Values/                        # missing_values_records.csv
│   ├── Duplicates/                            # duplicate_records.csv
│   ├── Invalid_Geometries/                    # invalid_geometries.csv, invalid_geometries.geojson, repaired_geometries_comparison.csv
│   ├── CRS_Errors/                            # crs_errors.csv
│   ├── Topology_Errors/                       # topology_errors.csv
│   ├── Referential_Integrity/                 # referential_integrity_errors.csv
│   ├── rejected_records.csv                   # Master consolidated rejected records register
│   ├── exception_log.csv                      # Central exception lifecycle tracking
│   ├── correction_history.csv                 # Detailed transformation history
│   └── missing_value_handling_log.csv         # Field-specific imputation rules log
│
├── 07_Validation_Reports/
│   ├── Profiling/                             # dataset_profile_report.md
│   ├── Geometry/                              # geometry_validation_report.json, geometry_repair_log.csv
│   ├── CRS/                                   # crs_transformation_report.csv, crs_validation_report.json
│   ├── Topology/                              # topology_report.json, spatial_exceptions.geojson
│   ├── Referential_Integrity/                 # foreign_key_report.csv, referential_integrity_report.json
│   └── Data_Quality/                          # data_quality_summary.json, dataset_quality_scores.csv, data_quality_report.md
│
├── 08_Visualisations/
│   └── Charts/                                # 10 High-resolution (300 DPI) publication-quality charts
│       ├── 01_records_before_after_cleaning.png
│       ├── 02_missing_values_by_dataset.png
│       ├── 03_duplicates_by_dataset.png
│       ├── 04_valid_vs_invalid_geometries.png
│       ├── 05_geometry_repair_statistics.png
│       ├── 06_state_wise_parcel_counts.png
│       ├── 07_district_wise_parcel_counts.png
│       ├── 08_land_use_distribution.png
│       ├── 09_dataset_quality_scores.png
│       └── 10_referential_integrity_failures.png
│
├── 09_ETL_Scripts/
│   ├── Extraction/01_extract_data.py
│   ├── Profiling/02_profile_data.py
│   ├── Cleaning/03_handle_missing_values.py
│   ├── Cleaning/04_detect_duplicates.py
│   ├── Cleaning/05_standardise_attributes.py
│   ├── Geometry/06_validate_geometries.py
│   ├── Geometry/07_repair_geometries.py
│   ├── CRS/08_transform_crs.py
│   ├── Validation/09_validate_topology.py
│   ├── Validation/10_validate_referential_integrity.py
│   ├── Integration/11_integrate_datasets.py
│   ├── Reporting/12_generate_clean_outputs.py
│   └── Reporting/13_generate_quality_reports.py
│
├── 10_Logs/
│   └── etl_pipeline.log                       # Full chronological pipeline execution log
│
├── 11_Documentation/
│   ├── ETL_Technical_Documentation.md         # Comprehensive engineering report
│   ├── Data_Cleaning_Methodology.md           # Imputation and deduplication methodology
│   ├── Geometry_Validation_Methodology.md     # OGC spatial validity and repair methodology
│   ├── CRS_Transformation_Methodology.md      # Geodesic vs projected coordinate standards
│   ├── Data_Quality_Methodology.md            # 6-dimensional quality assessment framework
│   ├── Data_Lineage_Report.md                 # Cryptographic lineage and audit register
│   └── POSTGIS_READINESS.md                   # DDL schemas, spatial indexes, and PostGIS ingestion commands
│
├── 12_Study_Material/
│   ├── MODULE_2_COMPLETE_STUDY_GUIDE.md       # 27 Core topics explained from first principles
│   ├── MODULE_2_CHANGELOG_AND_EXPLANATION.md  # Dataset-by-dataset chronological audit changelog
│   ├── MODULE_2_BEFORE_AFTER_EXAMPLES.md      # Practical Before-Problem-Action-After-Reason records
│   ├── MODULE_2_PYTHON_CODE_EXPLANATION.md    # Beginner-friendly code walkthrough
│   ├── MODULE_2_TECHNOLOGY_EXPLANATION.md     # In-depth role of GIS libraries (Pandas, Shapely, etc.)
│   ├── MODULE_2_VIVA_QUESTIONS_AND_ANSWERS.md # 50+ In-depth viva voce questions and answers
│   └── MODULE_2_REVISION_NOTES.md             # Formulas, definitions, 2-min & 5-min presentation scripts
│
└── 13_Final_Deliverables/
    ├── MODULE_2_COMPLETION_REPORT.md          # Formal engineering project sign-off report
    ├── MODULE_2_FINAL_AUDIT.md                # Independent verification checklist and manifest
    └── module2_data_quality_dashboard.xlsx    # 13-sheet comprehensive audit workbook
```

---

### 4. Quickstart Execution Guide

#### Environment Prerequisites
Ensure Python 3.10+ is installed with standard GIS packages:
```powershell
pip install -r requirements.txt
```

#### Run Entire Master Pipeline (All 13 Stages)
```powershell
python run_etl.py
```

#### Run Specific Stage Only
```powershell
# Run Stage 01 (Extraction) only
python run_etl.py --stage 01

# Run Stage 06 (Geometry Validation) only
python run_etl.py --stage 06

# Run Stages 08 through 11 (CRS, Topology, Referential Integrity, Integration)
python run_etl.py --from-stage 08 --to-stage 11
```

---

### 5. Summary of Processed Datasets & Records

| Category | Dataset Name | Records | Format | Primary Identifier | Clean Location |
|---|---|---|---|---|---|
| Geospatial | `states` | 3 | GeoJSON | `state_id` | `05_Cleaned_Geospatial_Data/Administrative_Geography/` |
| Geospatial | `districts` | 15 | GeoJSON | `district_id` | `05_Cleaned_Geospatial_Data/Administrative_Geography/` |
| Geospatial | `villages` | 75 | GeoJSON | `village_id` | `05_Cleaned_Geospatial_Data/Administrative_Geography/` |
| Geospatial | `parcels` | 5,250 | GeoJSON | `parcel_id` | `05_Cleaned_Geospatial_Data/Parcels/` |
| Geospatial | `land_use` | 5,250 | GeoJSON/CSV | `land_use_id` | `05_Cleaned_Geospatial_Data/Land_Use/` |
| Geospatial | `roads` | 375 | GeoJSON | `road_id` | `05_Cleaned_Geospatial_Data/Roads/` |
| Geospatial | `water_bodies` | 105 | GeoJSON | `waterbody_id` | `05_Cleaned_Geospatial_Data/Water_Bodies/` |
| Geospatial | `utilities` | 900 | GeoJSON | `utility_id` | `05_Cleaned_Geospatial_Data/Utilities/` |
| Geospatial | `land_restrictions` | 450 | GeoJSON/CSV | `restriction_id` | `05_Cleaned_Geospatial_Data/Land_Restrictions/` |
| Tabular | `survey_numbers` | 5,250 | CSV | `survey_id` | `04_Cleaned_Tabular_Data/ULPIN/` |
| Tabular | `ulpin_records` | 5,250 | CSV | `ulpin` | `04_Cleaned_Tabular_Data/ULPIN/` |
| Tabular | `ownership_records` | 6,748 | CSV | `owner_id` | `04_Cleaned_Tabular_Data/Ownership/` |
| Tabular | `ror_records` | 5,250 | CSV | `ror_id` | `04_Cleaned_Tabular_Data/RoR/` |
| Tabular | `property_registration` | 2,500 | CSV | `registration_id` | `04_Cleaned_Tabular_Data/Registration/` |
| Tabular | `property_tax` | 10,500 | CSV | `tax_id` | `04_Cleaned_Tabular_Data/Property_Tax/` |
| Tabular | `mortgages_encumbrances` | 1,250 | CSV | `encumbrance_id` | `04_Cleaned_Tabular_Data/Mortgages/` |
| Tabular | `building_permits` | 950 | CSV | `permit_id` | `04_Cleaned_Tabular_Data/Building_Permits/` |
| Tabular | `audit_history` | 3,500 | CSV | `audit_id` | `04_Cleaned_Tabular_Data/Audit_History/` |

**Total Records Cleaned & Audited:** **53,621** (Excluding auxiliary source logs)  
**Total Spatial Geometries:** **12,423**  
**Mean Quality Score:** **99.93% (Grade A+)**
