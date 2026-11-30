# LAND STACK: POSTGRESQL / POSTGIS READINESS & DATABASE ARCHITECTURE
## Module 2: Data Preparation, Schemas, Spatial Indexes, and Ingestion Specifications

---

### 1. Executive Summary

This document specifies the technical blueprint for ingesting all cleaned tabular and geospatial datasets produced in Module 2 into an enterprise-grade **PostgreSQL 16+ / PostGIS 3.4+** relational database.

All datasets have been standardized, validated, and normalized in Module 2 to ensure zero friction during database migration:
- **Geometry Format:** Standard GeoJSON compliant with RFC 7946, topologically valid in `EPSG:4326`.
- **Tabular Format:** Standard CSV with UTF-8 encoding, lowercase `snake_case` column headers, and ISO 8601 timestamps (`YYYY-MM-DD`).
- **Identifiers:** Preserved string identifiers (`parcel_id`, `simulated_ulpin`, `state_id`, etc.) with zero leading-zero truncation.
- **Referential Integrity:** 100% verified foreign key mappings across all 18 core tables.

---

### 2. Database Schema DDL Definitions

```sql
-- Enable PostGIS Spatial Extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create Schema
CREATE SCHEMA IF NOT EXISTS landstack;
SET search_path TO landstack, public;

--------------------------------------------------------------------------------
-- 1. ADMINISTRATIVE GEOGRAPHY
--------------------------------------------------------------------------------

CREATE TABLE states (
    state_id VARCHAR(10) PRIMARY KEY,
    state_code VARCHAR(5) NOT NULL UNIQUE,
    state_name VARCHAR(50) NOT NULL UNIQUE,
    state_abbr VARCHAR(5) NOT NULL,
    ref_latitude NUMERIC(9,6) NOT NULL,
    ref_longitude NUMERIC(9,6) NOT NULL,
    sample_district_count INTEGER NOT NULL,
    sample_village_count INTEGER NOT NULL,
    boundary_type VARCHAR(50) NOT NULL,
    crs VARCHAR(20) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

CREATE TABLE districts (
    district_id VARCHAR(20) PRIMARY KEY,
    district_code VARCHAR(10) NOT NULL UNIQUE,
    district_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    headquarters VARCHAR(100) NOT NULL,
    latitude NUMERIC(9,6) NOT NULL,
    longitude NUMERIC(9,6) NOT NULL,
    sample_village_count INTEGER NOT NULL,
    boundary_type VARCHAR(50) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

CREATE TABLE villages (
    village_id VARCHAR(30) PRIMARY KEY,
    village_code VARCHAR(20) NOT NULL UNIQUE,
    village_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    village_type VARCHAR(50) NOT NULL,
    population_category VARCHAR(50) NOT NULL,
    target_parcel_count INTEGER NOT NULL,
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    boundary_type VARCHAR(50) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

--------------------------------------------------------------------------------
-- 2. CADASTRAL PARCEL MASTER & ULPIN
--------------------------------------------------------------------------------

CREATE TABLE parcels (
    parcel_id VARCHAR(30) PRIMARY KEY,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_name VARCHAR(100) NOT NULL,
    survey_number VARCHAR(50) NOT NULL,
    sub_survey_number VARCHAR(50) NOT NULL,
    parcel_number VARCHAR(50) NOT NULL,
    land_type VARCHAR(50) NOT NULL,
    land_use_category VARCHAR(50) NOT NULL,
    area_sq_m NUMERIC(12,2) NOT NULL,
    area_hectares NUMERIC(10,4) NOT NULL,
    perimeter_m NUMERIC(10,2) NOT NULL,
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    simulated_ulpin VARCHAR(30) NOT NULL UNIQUE,
    record_status VARCHAR(20) NOT NULL,
    created_at DATE NOT NULL,
    updated_at DATE NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

CREATE TABLE ulpin_records (
    ulpin VARCHAR(30) PRIMARY KEY REFERENCES parcels(simulated_ulpin),
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_code VARCHAR(5) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_code VARCHAR(10) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_code VARCHAR(20) NOT NULL,
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    generation_method VARCHAR(100) NOT NULL,
    generation_timestamp TIMESTAMP NOT NULL,
    uniqueness_status VARCHAR(20) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    disclaimer TEXT NOT NULL
);

--------------------------------------------------------------------------------
-- 3. SPATIAL SUPPORTING INFRASTRUCTURE
--------------------------------------------------------------------------------

CREATE TABLE land_use (
    land_use_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_name VARCHAR(100) NOT NULL,
    land_use_category VARCHAR(50) NOT NULL,
    land_use_subcategory VARCHAR(100) NOT NULL,
    parcel_category VARCHAR(50) NOT NULL,
    classification_year INTEGER NOT NULL,
    classification_source VARCHAR(100) NOT NULL,
    confidence_score NUMERIC(5,2) NOT NULL,
    area_sq_m NUMERIC(12,2) NOT NULL,
    area_hectares NUMERIC(10,4) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

CREATE TABLE roads (
    road_id VARCHAR(30) PRIMARY KEY,
    road_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_name VARCHAR(100) NOT NULL,
    road_category VARCHAR(50) NOT NULL,
    road_surface VARCHAR(50) NOT NULL,
    road_width_m NUMERIC(8,2) NOT NULL,
    road_length_m NUMERIC(10,2) NOT NULL,
    connectivity_info TEXT NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(LineString, 4326) NOT NULL
);

CREATE TABLE water_bodies (
    waterbody_id VARCHAR(30) PRIMARY KEY,
    waterbody_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    state_name VARCHAR(50) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_name VARCHAR(100) NOT NULL,
    waterbody_type VARCHAR(50) NOT NULL,
    geometry_type VARCHAR(30) NOT NULL,
    perennial_status VARCHAR(30) NOT NULL,
    approx_area_sq_m NUMERIC(12,2) NOT NULL,
    approx_length_m NUMERIC(10,2) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Geometry, 4326) NOT NULL
);

CREATE TABLE utilities (
    utility_id VARCHAR(30) PRIMARY KEY,
    utility_type VARCHAR(50) NOT NULL,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    village_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    installation_year INTEGER NOT NULL,
    operational_status VARCHAR(30) NOT NULL,
    capacity_spec VARCHAR(100) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Geometry, 4326) NOT NULL
);

CREATE TABLE land_restrictions (
    restriction_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    restriction_type VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    effective_date DATE NOT NULL,
    expiry_date DATE,
    status VARCHAR(30) NOT NULL,
    issuing_authority VARCHAR(100) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

--------------------------------------------------------------------------------
-- 4. DEPARTMENTAL TABULAR REGISTERS
--------------------------------------------------------------------------------

CREATE TABLE ownership_records (
    owner_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    ownership_type VARCHAR(50) NOT NULL,
    ownership_percentage NUMERIC(5,2) NOT NULL CHECK (ownership_percentage > 0 AND ownership_percentage <= 100),
    fictional_address TEXT NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id),
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id),
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id),
    acquisition_date DATE NOT NULL,
    ownership_status VARCHAR(30) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE ror_records (
    ror_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    survey_number VARCHAR(50) NOT NULL,
    sub_survey_number VARCHAR(50) NOT NULL,
    primary_owner_id VARCHAR(30) NOT NULL,
    land_classification VARCHAR(50) NOT NULL,
    cultivation_details VARCHAR(100) NOT NULL,
    irrigation_status VARCHAR(50) NOT NULL,
    tenure_type VARCHAR(50) NOT NULL,
    state_ror_extract_type VARCHAR(50) NOT NULL,
    state_specific_metadata JSONB NOT NULL,
    record_year INTEGER NOT NULL,
    record_status VARCHAR(30) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE property_registration (
    registration_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    deed_number VARCHAR(50) NOT NULL UNIQUE,
    deed_type VARCHAR(50) NOT NULL,
    seller_owner_id VARCHAR(30) NOT NULL,
    buyer_owner_id VARCHAR(30) NOT NULL,
    registration_date DATE NOT NULL,
    transaction_value_inr NUMERIC(14,2) NOT NULL CHECK (transaction_value_inr > 0),
    stamp_duty_inr NUMERIC(12,2) NOT NULL,
    registration_fee_inr NUMERIC(10,2) NOT NULL,
    sub_registrar_office VARCHAR(100) NOT NULL,
    registration_status VARCHAR(30) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE property_tax (
    tax_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    financial_year VARCHAR(15) NOT NULL,
    taxable_value_inr NUMERIC(14,2) NOT NULL,
    tax_amount_inr NUMERIC(12,2) NOT NULL,
    penalty_inr NUMERIC(10,2) NOT NULL,
    total_payable_inr NUMERIC(12,2) NOT NULL,
    payment_status VARCHAR(30) NOT NULL,
    payment_date DATE,
    tax_authority VARCHAR(100) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE mortgages_encumbrances (
    encumbrance_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    mortgage_id VARCHAR(50) NOT NULL UNIQUE,
    lender_name VARCHAR(100) NOT NULL,
    loan_amount_inr NUMERIC(14,2) NOT NULL CHECK (loan_amount_inr > 0),
    mortgage_date DATE NOT NULL,
    loan_status VARCHAR(30) NOT NULL,
    release_date DATE,
    encumbrance_status VARCHAR(30) NOT NULL,
    charge_type VARCHAR(50) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE building_permits (
    permit_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    application_number VARCHAR(50) NOT NULL UNIQUE,
    permit_type VARCHAR(50) NOT NULL,
    proposed_construction_area_sq_m NUMERIC(10,2) NOT NULL,
    building_height_m NUMERIC(6,2) NOT NULL,
    application_date DATE NOT NULL,
    approval_date DATE,
    approval_status VARCHAR(30) NOT NULL,
    authority_name VARCHAR(100) NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);

CREATE TABLE audit_history (
    audit_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id),
    simulated_ulpin VARCHAR(30) NOT NULL,
    operation_type VARCHAR(30) NOT NULL,
    table_name VARCHAR(50) NOT NULL,
    old_value TEXT,
    new_value TEXT,
    modified_by VARCHAR(100) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    change_reason TEXT NOT NULL,
    data_status VARCHAR(20) NOT NULL,
    provenance TEXT NOT NULL
);
```

---

### 3. Spatial Index Recommendations (GiST & SP-GiST)

In high-concurrency spatial cadastre applications, GiST (Generalized Search Tree) indexes provide logarithmic search complexity for R-Tree bounding-box overlap operators (`&&`, `ST_Intersects`, `ST_Contains`).

```sql
-- Spatial GiST Indexes for High-Performance Geospatial Queries
CREATE INDEX idx_states_geom ON states USING GIST (geom);
CREATE INDEX idx_districts_geom ON districts USING GIST (geom);
CREATE INDEX idx_villages_geom ON villages USING GIST (geom);
CREATE INDEX idx_parcels_geom ON parcels USING GIST (geom);
CREATE INDEX idx_land_use_geom ON land_use USING GIST (geom);
CREATE INDEX idx_roads_geom ON roads USING GIST (geom);
CREATE INDEX idx_water_bodies_geom ON water_bodies USING GIST (geom);
CREATE INDEX idx_utilities_geom ON utilities USING GIST (geom);
CREATE INDEX idx_land_restrictions_geom ON land_restrictions USING GIST (geom);

-- B-Tree Indexes on High-Frequency Foreign Keys
CREATE INDEX idx_parcels_village_id ON parcels(village_id);
CREATE INDEX idx_parcels_simulated_ulpin ON parcels(simulated_ulpin);
CREATE INDEX idx_ownership_parcel_id ON ownership_records(parcel_id);
CREATE INDEX idx_tax_parcel_id ON property_tax(parcel_id);
CREATE INDEX idx_mortgages_parcel_id ON mortgages_encumbrances(parcel_id);
CREATE INDEX idx_permits_parcel_id ON building_permits(parcel_id);
CREATE INDEX idx_audit_parcel_id ON audit_history(parcel_id);
```

---

### 4. PostGIS Ingestion Instructions

#### Method A: Using `ogr2ogr` (GDAL Vector Translation)
```bash
# Ingest Parcels GeoJSON into PostGIS
ogr2ogr -f "PostgreSQL" PG:"host=localhost port=5432 dbname=landstack_db user=postgres password=secret" \
    "05_Cleaned_Geospatial_Data/Parcels/parcels.geojson" \
    -nln landstack.parcels -overwrite -lco GEOMETRY_NAME=geom -lco FID=parcel_id -a_srs EPSG:4326
```

#### Method B: Using Python `GeoPandas` with `SQLAlchemy`
```python
from sqlalchemy import create_engine
import geopandas as gpd

engine = create_engine('postgresql://postgres:secret@localhost:5432/landstack_db')

# Ingest Parcels
gdf = gpd.read_file('05_Cleaned_Geospatial_Data/Parcels/parcels.geojson')
gdf.to_postgis('parcels', engine, schema='landstack', if_exists='replace', index=False)
```

#### Method C: Tabular Ingestion via PostgreSQL `\copy`
```sql
-- Fast Bulk Loading of Property Tax CSV
\copy landstack.property_tax FROM '04_Cleaned_Tabular_Data/Property_Tax/property_tax.csv' WITH (FORMAT csv, HEADER true);
```

---

### 5. Benchmark PostGIS Spatial Queries for Land Stack

```sql
-- 1. Identify Parcels Overlapping Any Active Land Restriction
SELECT p.parcel_id, p.simulated_ulpin, r.restriction_type, r.issuing_authority
FROM landstack.parcels p
JOIN landstack.land_restrictions r ON ST_Intersects(p.geom, r.geom)
WHERE r.status = 'Active';

-- 2. Find All Utilities Located Within 50 Metres of a Parcel Boundary (Metric Calculation)
SELECT p.parcel_id, u.utility_type, u.operational_status,
       ROUND(ST_Distance(p.geom::geography, u.geom::geography)::numeric, 2) AS distance_meters
FROM landstack.parcels p
JOIN landstack.utilities u ON ST_DWithin(p.geom::geography, u.geom::geography, 50.0)
WHERE p.parcel_id = 'MH-PUN-HAV-0001';

-- 3. Cadastral Cadastre Area Discrepancy Check (Calculated Geodetic vs Registered Sq.m)
SELECT parcel_id, area_sq_m AS registered_area,
       ROUND(ST_Area(geom::geography)::numeric, 2) AS geodetic_calculated_area,
       ROUND(ABS(ST_Area(geom::geography) - area_sq_m)::numeric, 2) AS area_difference_sq_m
FROM landstack.parcels
ORDER BY area_difference_sq_m DESC
LIMIT 10;
```
