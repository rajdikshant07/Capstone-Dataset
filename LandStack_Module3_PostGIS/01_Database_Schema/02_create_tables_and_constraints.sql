-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 02: DDL Tables, Spatial Columns, Primary Keys, Foreign Keys, & Constraints
-- =============================================================================

SET search_path TO landstack, public;

-- Drop tables in reverse topological order if re-executing
DROP TABLE IF EXISTS audit_history CASCADE;
DROP TABLE IF EXISTS building_permits CASCADE;
DROP TABLE IF EXISTS mortgages_encumbrances CASCADE;
DROP TABLE IF EXISTS property_tax CASCADE;
DROP TABLE IF EXISTS property_registration CASCADE;
DROP TABLE IF EXISTS ror_records CASCADE;
DROP TABLE IF EXISTS ownership_records CASCADE;
DROP TABLE IF EXISTS land_restrictions CASCADE;
DROP TABLE IF EXISTS utilities CASCADE;
DROP TABLE IF EXISTS water_bodies CASCADE;
DROP TABLE IF EXISTS roads CASCADE;
DROP TABLE IF EXISTS land_use CASCADE;
DROP TABLE IF EXISTS survey_numbers CASCADE;
DROP TABLE IF EXISTS ulpin_records CASCADE;
DROP TABLE IF EXISTS parcels CASCADE;
DROP TABLE IF EXISTS villages CASCADE;
DROP TABLE IF EXISTS districts CASCADE;
DROP TABLE IF EXISTS states CASCADE;

-- =============================================================================
-- 1. ADMINISTRATIVE HIERARCHY
-- =============================================================================

-- Table 1: States
CREATE TABLE states (
    state_id VARCHAR(10) PRIMARY KEY,
    state_code VARCHAR(10) NOT NULL UNIQUE,
    state_name VARCHAR(100) NOT NULL,
    state_abbr VARCHAR(10) NOT NULL,
    ref_latitude NUMERIC(9,6) NOT NULL,
    ref_longitude NUMERIC(9,6) NOT NULL,
    sample_district_count INTEGER NOT NULL CHECK (sample_district_count > 0),
    sample_village_count INTEGER NOT NULL CHECK (sample_village_count > 0),
    boundary_type VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC_STATE_ENVELOPE',
    crs VARCHAR(100) NOT NULL DEFAULT 'EPSG:4326',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Polygon, 4326) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_states_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 2: Districts
CREATE TABLE districts (
    district_id VARCHAR(20) PRIMARY KEY,
    district_code VARCHAR(10) NOT NULL,
    district_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    headquarters VARCHAR(100) NOT NULL,
    latitude NUMERIC(9,6) NOT NULL,
    longitude NUMERIC(9,6) NOT NULL,
    sample_village_count INTEGER NOT NULL CHECK (sample_village_count > 0),
    boundary_type VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC_ENVELOPE',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Polygon, 4326) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_districts_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 3: Villages
CREATE TABLE villages (
    village_id VARCHAR(30) PRIMARY KEY,
    village_code VARCHAR(20) NOT NULL,
    village_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    village_type VARCHAR(50) NOT NULL,
    population_category VARCHAR(50) NOT NULL,
    target_parcel_count INTEGER NOT NULL CHECK (target_parcel_count > 0),
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    boundary_type VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC_ENVELOPE',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Polygon, 4326) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_villages_geom_valid CHECK (ST_IsValid(geometry))
);

-- =============================================================================
-- 2. MASTER CADASTRE & IDENTIFICATION
-- =============================================================================

-- Table 4: Cadastral Parcels
CREATE TABLE parcels (
    parcel_id VARCHAR(30) PRIMARY KEY,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_name VARCHAR(100) NOT NULL,
    survey_number VARCHAR(20) NOT NULL,
    sub_survey_number VARCHAR(20) NOT NULL,
    parcel_number VARCHAR(20) NOT NULL,
    land_type VARCHAR(50) NOT NULL,
    land_use_category VARCHAR(50) NOT NULL,
    area_sq_m NUMERIC(14,4) NOT NULL CHECK (area_sq_m > 0),
    area_hectares NUMERIC(10,4) NOT NULL CHECK (area_hectares > 0),
    perimeter_m NUMERIC(12,4) NOT NULL CHECK (perimeter_m > 0),
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    simulated_ulpin VARCHAR(30) NOT NULL UNIQUE,
    record_status VARCHAR(30) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    geometry geometry(Polygon, 4326) NOT NULL,
    CONSTRAINT chk_parcels_geom_valid CHECK (ST_IsValid(geometry)),
    CONSTRAINT chk_parcels_status CHECK (record_status IN ('active', 'inactive', 'subdivided', 'amalgamated', 'disputed'))
);

-- Table 5: ULPIN Registry (Unique Land Parcel Identification Number)
CREATE TABLE ulpin_records (
    ulpin VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL UNIQUE REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_code VARCHAR(10) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_code VARCHAR(10) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_code VARCHAR(20) NOT NULL,
    centroid_latitude NUMERIC(9,6) NOT NULL,
    centroid_longitude NUMERIC(9,6) NOT NULL,
    generation_method VARCHAR(50) NOT NULL,
    generation_timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    uniqueness_status VARCHAR(30) NOT NULL DEFAULT 'verified_unique',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC_SIMULATION',
    disclaimer TEXT NOT NULL
);

-- Table 6: Cadastral Survey Numbers
CREATE TABLE survey_numbers (
    survey_id VARCHAR(30) PRIMARY KEY,
    survey_number VARCHAR(20) NOT NULL,
    sub_survey_number VARCHAR(20) NOT NULL,
    full_survey_reference VARCHAR(50) NOT NULL,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    survey_year INTEGER NOT NULL CHECK (survey_year BETWEEN 1900 AND 2100),
    survey_type VARCHAR(50) NOT NULL,
    survey_status VARCHAR(30) NOT NULL DEFAULT 'verified',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL
);

-- =============================================================================
-- 3. SPATIAL INFRASTRUCTURE & RESTRICTIONS
-- =============================================================================

-- Table 7: Land Use Classification
CREATE TABLE land_use (
    land_use_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_name VARCHAR(100) NOT NULL,
    land_use_category VARCHAR(50) NOT NULL,
    land_use_subcategory VARCHAR(50) NOT NULL,
    parcel_category VARCHAR(50) NOT NULL,
    classification_year INTEGER NOT NULL CHECK (classification_year BETWEEN 1900 AND 2100),
    classification_source VARCHAR(100) NOT NULL,
    confidence_score NUMERIC(5,2) NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 100),
    area_sq_m NUMERIC(14,4) NOT NULL CHECK (area_sq_m > 0),
    area_hectares NUMERIC(10,4) NOT NULL CHECK (area_hectares > 0),
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Polygon, 4326) NOT NULL,
    CONSTRAINT chk_land_use_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 8: Road Network
CREATE TABLE roads (
    road_id VARCHAR(30) PRIMARY KEY,
    road_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_name VARCHAR(100) NOT NULL,
    road_category VARCHAR(50) NOT NULL,
    road_surface VARCHAR(50) NOT NULL,
    road_width_m NUMERIC(6,2) NOT NULL CHECK (road_width_m > 0),
    road_length_m NUMERIC(12,2) NOT NULL CHECK (road_length_m > 0),
    connectivity_info VARCHAR(100) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(LineString, 4326) NOT NULL,
    CONSTRAINT chk_roads_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 9: Water Bodies
CREATE TABLE water_bodies (
    waterbody_id VARCHAR(30) PRIMARY KEY,
    waterbody_name VARCHAR(100) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_name VARCHAR(100) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_name VARCHAR(100) NOT NULL,
    waterbody_type VARCHAR(50) NOT NULL,
    geometry_type VARCHAR(30) NOT NULL,
    perennial_status VARCHAR(30) NOT NULL,
    approx_area_sq_m NUMERIC(14,4) NOT NULL,
    approx_length_m NUMERIC(12,2) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Geometry, 4326) NOT NULL,
    CONSTRAINT chk_water_bodies_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 10: Utilities & Public Infrastructure
CREATE TABLE utilities (
    utility_id VARCHAR(30) PRIMARY KEY,
    utility_type VARCHAR(50) NOT NULL,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_name VARCHAR(100) NOT NULL,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    installation_year INTEGER NOT NULL CHECK (installation_year BETWEEN 1900 AND 2100),
    operational_status VARCHAR(30) NOT NULL,
    capacity_spec VARCHAR(100) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Geometry, 4326) NOT NULL,
    CONSTRAINT chk_utilities_geom_valid CHECK (ST_IsValid(geometry))
);

-- Table 11: Land Restrictions & Protected Zones
CREATE TABLE land_restrictions (
    restriction_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    restriction_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    effective_date DATE NOT NULL,
    expiry_date DATE,
    status VARCHAR(30) NOT NULL DEFAULT 'active',
    issuing_authority VARCHAR(100) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    geometry geometry(Polygon, 4326) NOT NULL,
    CONSTRAINT chk_restrictions_geom_valid CHECK (ST_IsValid(geometry)),
    CONSTRAINT chk_restriction_dates CHECK (expiry_date IS NULL OR expiry_date >= effective_date)
);

-- =============================================================================
-- 4. DEPARTMENTAL REGISTRIES
-- =============================================================================

-- Table 12: Ownership Records (Revenue Department)
CREATE TABLE ownership_records (
    owner_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    owner_name VARCHAR(150) NOT NULL,
    ownership_type VARCHAR(50) NOT NULL,
    ownership_percentage NUMERIC(5,2) NOT NULL CHECK (ownership_percentage > 0 AND ownership_percentage <= 100),
    fictional_address TEXT NOT NULL,
    state_id VARCHAR(10) NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    district_id VARCHAR(20) NOT NULL REFERENCES districts(district_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    village_id VARCHAR(30) NOT NULL REFERENCES villages(village_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    acquisition_date DATE NOT NULL,
    ownership_status VARCHAR(30) NOT NULL DEFAULT 'active',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL
);

-- Table 13: Record of Rights (RoR / 7/12 Extract / Jamabandi / 8A)
CREATE TABLE ror_records (
    ror_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    survey_number VARCHAR(20) NOT NULL,
    sub_survey_number VARCHAR(20) NOT NULL,
    primary_owner_id VARCHAR(30) NOT NULL,
    land_classification VARCHAR(50) NOT NULL,
    cultivation_details VARCHAR(100) NOT NULL,
    irrigation_status VARCHAR(50) NOT NULL,
    tenure_type VARCHAR(50) NOT NULL,
    state_ror_extract_type VARCHAR(50) NOT NULL,
    state_specific_metadata TEXT NOT NULL,
    record_year INTEGER NOT NULL CHECK (record_year BETWEEN 1900 AND 2100),
    record_status VARCHAR(30) NOT NULL DEFAULT 'verified',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL
);

-- Table 14: Property Registration (Sub-Registrar Office)
CREATE TABLE property_registration (
    registration_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    deed_number VARCHAR(50) NOT NULL,
    deed_type VARCHAR(50) NOT NULL,
    seller_owner_id VARCHAR(30) NOT NULL,
    buyer_owner_id VARCHAR(30) NOT NULL,
    registration_date DATE NOT NULL,
    transaction_value_inr NUMERIC(14,2) NOT NULL CHECK (transaction_value_inr >= 0),
    stamp_duty_inr NUMERIC(12,2) NOT NULL CHECK (stamp_duty_inr >= 0),
    registration_fee_inr NUMERIC(12,2) NOT NULL CHECK (registration_fee_inr >= 0),
    sub_registrar_office VARCHAR(100) NOT NULL,
    registration_status VARCHAR(30) NOT NULL DEFAULT 'registered',
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL
);

-- Table 15: Property Tax & Municipal Assessment
CREATE TABLE property_tax (
    tax_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    financial_year VARCHAR(20) NOT NULL,
    taxable_value_inr NUMERIC(14,2) NOT NULL CHECK (taxable_value_inr >= 0),
    tax_amount_inr NUMERIC(12,2) NOT NULL CHECK (tax_amount_inr >= 0),
    penalty_inr NUMERIC(10,2) NOT NULL DEFAULT 0.00 CHECK (penalty_inr >= 0),
    total_payable_inr NUMERIC(14,2) NOT NULL CHECK (total_payable_inr >= 0),
    payment_status VARCHAR(30) NOT NULL DEFAULT 'pending',
    payment_date DATE,
    tax_authority VARCHAR(100) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    CONSTRAINT chk_tax_payment_status CHECK (payment_status IN ('paid', 'pending', 'overdue', 'partially_paid'))
);

-- Table 16: Mortgages and Encumbrances (Financial Institutions)
CREATE TABLE mortgages_encumbrances (
    encumbrance_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    mortgage_id VARCHAR(50) NOT NULL,
    lender_name VARCHAR(150) NOT NULL,
    loan_amount_inr NUMERIC(14,2) NOT NULL CHECK (loan_amount_inr > 0),
    mortgage_date DATE NOT NULL,
    loan_status VARCHAR(30) NOT NULL DEFAULT 'active',
    release_date DATE,
    encumbrance_status VARCHAR(30) NOT NULL DEFAULT 'encumbered',
    charge_type VARCHAR(50) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    CONSTRAINT chk_mortgage_dates CHECK (release_date IS NULL OR release_date >= mortgage_date),
    CONSTRAINT chk_encumbrance_status CHECK (encumbrance_status IN ('encumbered', 'cleared', 'disputed'))
);

-- Table 17: Building Permits & Planning Clearances
CREATE TABLE building_permits (
    permit_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    application_number VARCHAR(50) NOT NULL,
    permit_type VARCHAR(50) NOT NULL,
    proposed_construction_area_sq_m NUMERIC(10,2) NOT NULL CHECK (proposed_construction_area_sq_m > 0),
    building_height_m NUMERIC(6,2) NOT NULL CHECK (building_height_m > 0),
    application_date DATE NOT NULL,
    approval_date DATE,
    approval_status VARCHAR(30) NOT NULL DEFAULT 'submitted',
    authority_name VARCHAR(100) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    CONSTRAINT chk_permit_dates CHECK (approval_date IS NULL OR approval_date >= application_date),
    CONSTRAINT chk_permit_status CHECK (approval_status IN ('approved', 'rejected', 'in_review', 'submitted', 'conditional'))
);

-- Table 18: Audit History & Mutation Ledger
CREATE TABLE audit_history (
    audit_id VARCHAR(30) PRIMARY KEY,
    parcel_id VARCHAR(30) NOT NULL REFERENCES parcels(parcel_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    simulated_ulpin VARCHAR(30) NOT NULL,
    operation_type VARCHAR(30) NOT NULL,
    table_name VARCHAR(50) NOT NULL,
    old_value TEXT NOT NULL,
    new_value TEXT NOT NULL,
    modified_by VARCHAR(50) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    change_reason VARCHAR(255) NOT NULL,
    data_status VARCHAR(50) NOT NULL DEFAULT 'SYNTHETIC',
    provenance VARCHAR(255) NOT NULL,
    CONSTRAINT chk_audit_op CHECK (operation_type IN ('INSERT', 'UPDATE', 'DELETE', 'MUTATION', 'PARTITION', 'AMALGAMATION'))
);
