# Land Stack: Production Spatial Query Benchmarks

- **Total Queries Executed:** 10
- **Total Suite Latency:** 0.30s
- **Average Query Latency:** 29.84 ms
- **Results Output Directory:** `query_results/`

| ID | Spatial Query Name | Output Records | Execution Latency | Exported Result File |
|---|---|---|---|---|
| **Q01** | Single-Window ULPIN Identity Search & 360° Cadastre Dossier | 1 | 20.06 ms | [`query_01_ulpin_dossier.json`](query_results/query_01_ulpin_dossier.json) |
| **Q02** | Utility Infrastructure Proximity Buffer Analysis (ST_DWithin 50m) | 0 | 25.05 ms | [`query_02_utility_buffer_proximity.csv`](query_results/query_02_utility_buffer_proximity.csv) |
| **Q03** | Statutory Restriction Overlay Intersection (ST_Intersects) | 0 | 28.58 ms | [`query_03_statutory_restriction_overlay.csv`](query_results/query_03_statutory_restriction_overlay.csv) |
| **Q04** | Geodetic Ellipsoidal Area Discrepancy Detection (> 2% error) | 0 | 109.32 ms | [`query_04_area_discrepancy.csv`](query_results/query_04_area_discrepancy.csv) |
| **Q05** | Multi-Jurisdictional District Land Use Aggregation | 120 | 18.57 ms | [`query_05_district_land_use.csv`](query_results/query_05_district_land_use.csv) |
| **Q06** | Financial Due Diligence & Bank Mortgage Lien Clearance | 0 | 9.54 ms | [`query_06_bank_mortgage_clearance.csv`](query_results/query_06_bank_mortgage_clearance.csv) |
| **Q07** | Road Access & Connectivity Analysis (Landlocked Parcels) | 35 | 18.1 ms | [`query_07_landlocked_parcels.csv`](query_results/query_07_landlocked_parcels.csv) |
| **Q08** | Village Cadastral Boundary Enclosure Validation (ST_Within) | 50 | 46.6 ms | [`query_08_village_enclosure_validation.csv`](query_results/query_08_village_enclosure_validation.csv) |
| **Q09** | Spatial Density & Building Permit Absorption Analysis | 25 | 19.61 ms | [`query_09_building_permit_density.csv`](query_results/query_09_building_permit_density.csv) |
| **Q10** | Cadastral Mutation History & Temporal Audit Trail | 10 | 2.97 ms | [`query_10_mutation_audit_trail.json`](query_results/query_10_mutation_audit_trail.json) |

## Query Descriptions & Architectural Impact

1. **Q01 (ULPIN 360° Dossier):** Single-window retrieval delivering land parcel geometry, ownership registry, tenancy RoR, mortgages, and tax status in unified JSON.
2. **Q02 (Utility Proximity):** Employs `ST_DWithin` spatial indexing to identify safety hazard corridors within 50m of power lines and pipelines.
3. **Q03 (Restriction Overlay):** Computes polygon intersection geometries and exact encroachment percentage on environmentally protected buffers.
4. **Q04 (Geodetic Area Discrepancy):** Validates cadastral boundaries by calculating geodetic area on WGS 84 ellipsoid vs reported attribute values.
5. **Q05 (District Land Use Aggregation):** Generates aggregated land distribution KPIs across all 15 districts.
6. **Q06 (Mortgage Clearance):** Provides bank due-diligence checks to prevent double-pledging of mortgaged lands.
7. **Q07 (Road Connectivity / Landlocked):** Discovers landlocked agricultural parcels lacking right-of-way connectivity.
8. **Q08 (Village Cadastre Enclosure):** Topological `ST_Within` boundary validation to prevent cross-village cadastral spillover.
9. **Q09 (Building Permit Density):** Computes built-up construction absorption rates per hectare to monitor peri-urban growth.
10. **Q10 (Mutation Audit Trail):** Reconstructs the chronological chain of title, subdivisions, and mutations for any parcel.
