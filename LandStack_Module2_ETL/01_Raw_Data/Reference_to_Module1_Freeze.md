# MODULE 1 RAW DATA REFERENCE & PRESERVATION REGISTER

## Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
### Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration

---

### 1. Mandatory Data Preservation Policy

In accordance with strict data engineering and auditability standards for Land Stack:
1. **Module 1 datasets are permanently frozen and read-only.**
2. No script, pipeline, or user operation within Module 2 is permitted to write, overwrite, modify, move, or delete any file within the frozen Module 1 directory (`MODULE_1_FREEZE/`).
3. All ETL extraction processes access the raw datasets in read-only mode (`r` or GeoPandas/Pandas standard read routines).
4. All transformed, cleaned, repaired, integrated, and serialized outputs are written exclusively to `LandStack_Module2_ETL/`.
5. Every raw dataset has an immutable cryptographic hash (SHA-256) recorded in `MODULE_1_FREEZE/manifest.sha256` and verified during extraction.

---

### 2. Frozen Source Directory Specification

- **Logical Directory:** `MODULE_1_FREEZE/`
- **Canonical Workspace Location:** `D:\Study And Work\College\Seventh Semester\Capstone\MyRole\MODULE_1_FREEZE\`
- **Alternative Configured Location:** `D:\LandStack\MODULE_1_FREEZE\`
- **Freeze Status:** LOCKED & AUDITED (v1.0 Frozen Release)
- **Total Audited Core Records:** 53,632 records
- **Total Geometries:** 12,423 geometries (100% topologically valid in EPSG:4326)

---

### 3. Raw Source Datasets Inventory (18 Core Datasets)

| # | Dataset Key | Primary Source File | Format | Record Count | Source Domain |
|---|---|---|---|---|---|
| 1 | `states` | `01_Data_Acquisition/Administrative_Geography/states.geojson` | GeoJSON | 3 | Administrative Boundary |
| 2 | `districts` | `01_Data_Acquisition/Administrative_Geography/districts.geojson` | GeoJSON | 15 | Administrative Boundary |
| 3 | `villages` | `01_Data_Acquisition/Administrative_Geography/villages.geojson` | GeoJSON | 75 | Administrative Cadastral Unit |
| 4 | `parcels` | `01_Data_Acquisition/Parcel_Data/parcels.geojson` | GeoJSON | 5,250 | Land Cadastre Master |
| 5 | `land_use` | `01_Data_Acquisition/Land_Use/land_use.geojson` | GeoJSON | 5,250 | Spatial Land Classification |
| 6 | `roads` | `01_Data_Acquisition/Roads/roads.geojson` | GeoJSON | 375 | Transportation Infrastructure |
| 7 | `water_bodies` | `01_Data_Acquisition/Water_Bodies/water_bodies.geojson` | GeoJSON | 105 | Hydrological Features |
| 8 | `utilities` | `01_Data_Acquisition/Utilities/utilities.geojson` | GeoJSON | 900 | Infrastructure Network |
| 9 | `land_restrictions` | `02_Synthetic_Departmental_Records/Land_Restrictions/land_restrictions.geojson` | GeoJSON | 450 | Legal/Regulatory Encumbrance |
| 10 | `survey_numbers` | `01_Data_Acquisition/Survey_Records/survey_numbers.csv` | CSV | 5,250 | Revenue Survey Cadastre |
| 11 | `ulpin_records` | `03_ULPIN_Simulation/ulpin_records.csv` | CSV | 5,250 | Digital Unique Identifiers |
| 12 | `ownership_records` | `02_Synthetic_Departmental_Records/Ownership/ownership_records.csv` | CSV | 6,748 | Title & Ownership Register |
| 13 | `ror_records` | `02_Synthetic_Departmental_Records/RoR/ror_records.csv` | CSV | 5,250 | Record of Rights (7/12, Jamabandi, VF-7) |
| 14 | `property_registration` | `02_Synthetic_Departmental_Records/Registration/property_registration.csv` | CSV | 2,500 | Deed Conveyance Register |
| 15 | `property_tax` | `02_Synthetic_Departmental_Records/Property_Tax/property_tax.csv` | CSV | 10,500 | Municipal & Gram Panchayat Assessment |
| 16 | `mortgages_encumbrances` | `02_Synthetic_Departmental_Records/Mortgages/mortgages_encumbrances.csv` | CSV | 1,250 | Institutional Financial Charges |
| 17 | `building_permits` | `02_Synthetic_Departmental_Records/Building_Permits/building_permits.csv` | CSV | 950 | Urban Local Body Approvals |
| 18 | `audit_history` | `02_Synthetic_Departmental_Records/Audit_History/audit_history.csv` | CSV | 3,500 | Immutable Mutation Ledger |

**Total Core Raw Records:** **53,632**

---

### 4. Verification Checksum Manifest

Every extraction job in Module 2 computes real-time SHA-256 and MD5 hashes of these input files and validates them against `MODULE_1_FREEZE/manifest.sha256` to ensure zero tampering, bit-rot, or inadvertent modification.
