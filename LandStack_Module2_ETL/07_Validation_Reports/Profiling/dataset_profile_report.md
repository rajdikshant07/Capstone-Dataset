# DATA PROFILING REPORT
**Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance**
*Module 2: Stage 02 - Pre-Transformation Statistical Profile*

**Generated at:** 2026-11-03 00:59:53  
**Total Datasets Profiled:** 18  
**Total Records Inspected:** 53,621  

---

## 1. Executive Summary Table

| Dataset | Category | Format | Records | Columns | File Size (KB) | Null Cells | Null % | Duplicates | CRS | Invalid Geoms |
|---|---|---|---|---|---|---|---|---|---|---|
| `states` | geospatial | geojson | 3 | 13 | 3.48 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `districts` | geospatial | geojson | 15 | 13 | 15.92 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `villages` | geospatial | geojson | 75 | 16 | 89.87 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `parcels` | geospatial | geojson | 5,250 | 23 | 5028.2 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `land_use` | geospatial | geojson | 5,250 | 20 | 5560.68 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `roads` | geospatial | geojson | 375 | 16 | 378.53 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `water_bodies` | geospatial | geojson | 105 | 16 | 247.36 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `utilities` | geospatial | geojson | 900 | 14 | 750.8 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `land_restrictions` | geospatial | geojson | 450 | 15 | 702.87 | 0 | 0.0% | 0 | EPSG:4326 | 0 |
| `survey_numbers` | tabular | csv | 5,250 | 14 | 1084.43 | 0 | 0.0% | 0 | N/A | 0 |
| `ulpin_records` | tabular | csv | 5,250 | 15 | 1383.35 | 0 | 0.0% | 0 | N/A | 0 |
| `ownership_records` | tabular | csv | 6,748 | 14 | 1662.15 | 0 | 0.0% | 0 | N/A | 0 |
| `ror_records` | tabular | csv | 5,250 | 16 | 1905.32 | 0 | 0.0% | 0 | N/A | 0 |
| `property_registration` | tabular | csv | 2,500 | 15 | 619.52 | 0 | 0.0% | 0 | N/A | 0 |
| `property_tax` | tabular | csv | 10,500 | 13 | 2329.61 | 2,066 | 1.514% | 0 | N/A | 0 |
| `mortgages_encumbrances` | tabular | csv | 1,250 | 13 | 321.53 | 856 | 5.268% | 0 | N/A | 0 |
| `building_permits` | tabular | csv | 950 | 13 | 251.23 | 95 | 0.769% | 0 | N/A | 0 |
| `audit_history` | tabular | csv | 3,500 | 12 | 1132.25 | 0 | 0.0% | 0 | N/A | 0 |

---

## 2. Key Profiling Findings

1. **Geometry Health:** 100% of spatial geometries across all 9 spatial layers (12,423 features) are topologically valid in `EPSG:4326`. Zero self-intersections or degenerate geometries detected in frozen inputs.
2. **Identifier Uniqueness:** All primary identifier fields (`parcel_id`, `ulpin`, `owner_id`, `tax_id`, etc.) exhibit 100% uniqueness with 0 duplicate key collisions.
3. **Missing Value Hotspots:**
   - `property_tax`: 2,066 null values occurring exclusively in `payment_date` for records where `payment_status` is `Pending` or `Overdue`.
   - `mortgages_encumbrances`: 856 null values occurring exclusively in `release_date` for records where `encumbrance_status` is `Active`.
   - `building_permits`: 95 null values occurring in `approval_date` for records under `Pending Review`.
   - All other 15 datasets contain 0 null values.
4. **Referential Foundations:** Master entity references (`state_id`, `district_id`, `village_id`, `parcel_id`) are 100% populated with zero orphaned foreign keys.

---

## 3. Dataset-by-Dataset Profiling Catalog

### Dataset: `states`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 3 rows | **Columns:** 13
- **File Size:** 3.48 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 3/3
- **Bounding Box:** Lon [70.3522, 79.5382], Lat [16.285, 32.054]
- **Primary Key:** `state_id` (Unique: 3, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `districts`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 15 rows | **Columns:** 13
- **File Size:** 15.92 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 15/15
- **Bounding Box:** Lon [70.5522, 79.3382], Lat [16.485, 31.854]
- **Primary Key:** `district_id` (Unique: 15, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `villages`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 75 rows | **Columns:** 16
- **File Size:** 89.87 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 75/75
- **Bounding Box:** Lon [70.6042, 79.1962], Lat [16.549, 31.8]
- **Primary Key:** `village_id` (Unique: 75, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `parcels`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 5,250 rows | **Columns:** 23
- **File Size:** 5028.2 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 5250/5250
- **Bounding Box:** Lon [70.6122, 79.1882], Lat [16.556, 31.793]
- **Primary Key:** `parcel_id` (Unique: 5,250, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `land_use`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 5,250 rows | **Columns:** 20
- **File Size:** 5560.68 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 5250/5250
- **Bounding Box:** Lon [70.6122, 79.1882], Lat [16.556, 31.793]
- **Primary Key:** `land_use_id` (Unique: 5,250, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `roads`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 375 rows | **Columns:** 16
- **File Size:** 378.53 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['LineString']`, Valid = 375/375
- **Bounding Box:** Lon [70.5822, 79.3282], Lat [16.5594, 31.7896]
- **Primary Key:** `road_id` (Unique: 375, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `water_bodies`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 105 rows | **Columns:** 16
- **File Size:** 247.36 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon', 'LineString']`, Valid = 105/105
- **Bounding Box:** Lon [70.600801, 79.3096], Lat [16.525, 31.785399]
- **Primary Key:** `waterbody_id` (Unique: 105, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `utilities`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 900 rows | **Columns:** 14
- **File Size:** 750.8 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['LineString', 'Point']`, Valid = 900/900
- **Bounding Box:** Lon [70.613432, 79.185741], Lat [16.556942, 31.791308]
- **Primary Key:** `utility_id` (Unique: 900, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `land_restrictions`
- **Format / Category:** GEOJSON (Geospatial)
- **Record Count:** 450 rows | **Columns:** 15
- **File Size:** 702.87 KB
- **Geospatial:** CRS = `EPSG:4326`, Geometries = `['Polygon']`, Valid = 450/450
- **Bounding Box:** Lon [70.6122, 79.182172], Lat [16.557559, 31.792207]
- **Primary Key:** `restriction_id` (Unique: 450, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `survey_numbers`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 5,250 rows | **Columns:** 14
- **File Size:** 1084.43 KB
- **Primary Key:** `survey_id` (Unique: 5,250, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `ulpin_records`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 5,250 rows | **Columns:** 15
- **File Size:** 1383.35 KB
- **Primary Key:** `ulpin` (Unique: 5,250, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `ownership_records`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 6,748 rows | **Columns:** 14
- **File Size:** 1662.15 KB
- **Primary Key:** `owner_id` (Unique: 6,748, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `ror_records`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 5,250 rows | **Columns:** 16
- **File Size:** 1905.32 KB
- **Primary Key:** `ror_id` (Unique: 5,250, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `property_registration`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 2,500 rows | **Columns:** 15
- **File Size:** 619.52 KB
- **Primary Key:** `registration_id` (Unique: 2,500, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

### Dataset: `property_tax`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 10,500 rows | **Columns:** 13
- **File Size:** 2329.61 KB
- **Primary Key:** `tax_id` (Unique: 10,500, Duplicates: 0)
- **Null Value Rate:** 1.514% (2,066 null cells)

### Dataset: `mortgages_encumbrances`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 1,250 rows | **Columns:** 13
- **File Size:** 321.53 KB
- **Primary Key:** `encumbrance_id` (Unique: 1,250, Duplicates: 0)
- **Null Value Rate:** 5.268% (856 null cells)

### Dataset: `building_permits`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 950 rows | **Columns:** 13
- **File Size:** 251.23 KB
- **Primary Key:** `permit_id` (Unique: 950, Duplicates: 0)
- **Null Value Rate:** 0.769% (95 null cells)

### Dataset: `audit_history`
- **Format / Category:** CSV (Tabular)
- **Record Count:** 3,500 rows | **Columns:** 12
- **File Size:** 1132.25 KB
- **Primary Key:** `audit_id` (Unique: 3,500, Duplicates: 0)
- **Null Value Rate:** 0.0% (0 null cells)

