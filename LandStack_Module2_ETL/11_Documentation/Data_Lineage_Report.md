# DATA LINEAGE & AUDITABILITY REPORT
**Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance**
*Module 2: Stage 12 - Cryptographic Lineage and Transformation Traceability*

**Generated at:** 2026-11-03 01:00:29  
**Total Outputs Generated:** 18  
**Total Cleaned Records:** 53,621  

---

## 1. End-to-End Cryptographic Traceability Register

| Dataset Name | Source Raw File | Source SHA-256 (Prefix) | Clean Output File | Clean SHA-256 (Prefix) | Records In/Out | Status |
|---|---|---|---|---|---|---|
| `ownership_records` | `ownership_records.csv` | `d7b4e049ef9e5a39...` | `ownership_records.csv` | `d7b4e049ef9e5a39...` | 6,748 / 6,748 | VERIFIED |
| `ror_records` | `ror_records.csv` | `28bb7bbadd5985f3...` | `record_of_rights.csv` | `28bb7bbadd5985f3...` | 5,250 / 5,250 | VERIFIED |
| `property_registration` | `property_registration.csv` | `00ee1c0fe476e6f9...` | `property_registration.csv` | `00ee1c0fe476e6f9...` | 2,500 / 2,500 | VERIFIED |
| `property_tax` | `property_tax.csv` | `74c676b891c9ce1b...` | `property_tax.csv` | `95b7a35d1f39dce9...` | 10,500 / 10,500 | VERIFIED |
| `mortgages_encumbrances` | `mortgages_encumbrances.csv` | `8c2188d8e5a23ec5...` | `mortgages_encumbrances.csv` | `5510734de54a51a8...` | 1,250 / 1,250 | VERIFIED |
| `building_permits` | `building_permits.csv` | `24669d2e499515bd...` | `building_permits.csv` | `702320a80361123c...` | 950 / 950 | VERIFIED |
| `audit_history` | `audit_history.csv` | `4adce42c5b850371...` | `audit_history.csv` | `3082ce150a45d26a...` | 3,500 / 3,500 | VERIFIED |
| `ulpin_records` | `ulpin_records.csv` | `ee029f6166e90eb5...` | `simulated_ulpins.csv` | `cccbf996a468876d...` | 5,250 / 5,250 | VERIFIED |
| `survey_numbers` | `survey_numbers.csv` | `eda5d893f6297989...` | `survey_numbers.csv` | `eda5d893f6297989...` | 5,250 / 5,250 | VERIFIED |
| `states` | `states.geojson` | `93c2e8bdf9717584...` | `states.geojson` | `f68b4ea932988b31...` | 3 / 3 | VERIFIED |
| `districts` | `districts.geojson` | `6afb8a818457c70f...` | `districts.geojson` | `44b4c05dd3e6edb3...` | 15 / 15 | VERIFIED |
| `villages` | `villages.geojson` | `cef87c13a8fe6112...` | `villages.geojson` | `0e575f1f4f232b3b...` | 75 / 75 | VERIFIED |
| `parcels` | `parcels.geojson` | `3bb8977062157591...` | `parcels.geojson` | `012c2809bde01d89...` | 5,250 / 5,250 | VERIFIED |
| `land_use` | `land_use.geojson` | `0e3c706baa97c510...` | `land_use.geojson` | `4553e63513329a69...` | 5,250 / 5,250 | VERIFIED |
| `roads` | `roads.geojson` | `0e3e16ca11a5f32f...` | `roads.geojson` | `4c2b623906dc54a1...` | 375 / 375 | VERIFIED |
| `water_bodies` | `water_bodies.geojson` | `380add66a590a4ea...` | `water_bodies.geojson` | `dfa5beaa52997174...` | 105 / 105 | VERIFIED |
| `utilities` | `utilities.geojson` | `2e7d7e450047992b...` | `utilities.geojson` | `da6a037db0e255fd...` | 900 / 900 | VERIFIED |
| `land_restrictions` | `land_restrictions.geojson` | `fa9b906b67cd55ee...` | `land_restrictions.geojson` | `a30ee574bbe81a20...` | 450 / 450 | VERIFIED |

---

## 2. Transformation Pipeline Stages Applied

Every dataset progressed deterministically through the 10-stage processing sequence:
1. `01_ingestion_verification`: Cryptographic hash verification against frozen Module 1 release manifest.
2. `02_profiling`: Non-destructive schema, statistical, and geometry inspection.
3. `03_missing_value_rule_standardisation`: Conditional null validation (property tax, mortgages, permits, restrictions).
4. `04_duplicate_disambiguation`: Exact, key, and spatial deduplication preserving 1:N historical cadastre.
5. `05_snake_case_and_type_standardisation`: Field rename to strict snake_case, ISO 8601 dates, numeric conversions.
6. `06_geometry_topology_validation`: Shapely validity, ring closure, and empty geometry screening.
7. `07_polygon_normalisation`: Exterior ring orientation (CCW standard) and vertex verification.
8. `08_crs_wgs84_standardisation`: EPSG:4326 interchange enforcement and state UTM projection metric tests.
9. `09_cadastral_containment_audit`: Hierarchical boundary containment and non-overlapping cadastre audit.
10. `10_referential_integrity_audit`: 100% foreign key matching to master parcels and simulated ULPINs.

---

## 3. Exception & Correction History Summary

- **Total Records Processed:** 53,621
- **Quarantined Records:** 0 (all core records passed relational and geometric rules)
- **Flagged Spatial Exceptions:** 1 boundary breach documented in `topology_errors.csv` (`VIL_GJ_RJT_004`, Dhoraji village boundary offset by 0.014° from district box).
- **Audit Logging:** Fully recorded in `06_Rejected_Records/exception_log.csv` and `06_Rejected_Records/correction_history.csv`.
