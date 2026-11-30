-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 03: Spatial GiST (R-Tree) Indexes, B-Tree Key Indexes, & Performance Tuning
-- =============================================================================

SET search_path TO landstack, public;

-- =============================================================================
-- 1. SPATIAL GIST (GENERALIZED SEARCH TREE / R-TREE) INDEXES
-- Accelerates bounding box (&&), ST_Intersects, ST_Contains, ST_DWithin queries
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_states_geom_gist ON states USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_districts_geom_gist ON districts USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_villages_geom_gist ON villages USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_parcels_geom_gist ON parcels USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_land_use_geom_gist ON land_use USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_roads_geom_gist ON roads USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_water_bodies_geom_gist ON water_bodies USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_utilities_geom_gist ON utilities USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_land_restrictions_geom_gist ON land_restrictions USING GIST (geometry);

-- =============================================================================
-- 2. RELATIONAL B-TREE INDEXES FOR FOREIGN KEYS & FAST JOINS
-- =============================================================================

-- Administrative Hierarchy
CREATE INDEX IF NOT EXISTS idx_districts_state_id ON districts (state_id);
CREATE INDEX IF NOT EXISTS idx_villages_district_id ON villages (district_id);
CREATE INDEX IF NOT EXISTS idx_villages_state_id ON villages (state_id);

-- Cadastral Parcels
CREATE INDEX IF NOT EXISTS idx_parcels_village_id ON parcels (village_id);
CREATE INDEX IF NOT EXISTS idx_parcels_district_id ON parcels (district_id);
CREATE INDEX IF NOT EXISTS idx_parcels_state_id ON parcels (state_id);
CREATE INDEX IF NOT EXISTS idx_parcels_ulpin ON parcels (simulated_ulpin);
CREATE INDEX IF NOT EXISTS idx_parcels_survey ON parcels (survey_number, sub_survey_number);
CREATE INDEX IF NOT EXISTS idx_parcels_admin_hierarchy ON parcels (state_id, district_id, village_id);

-- ULPIN & Survey Registers
CREATE INDEX IF NOT EXISTS idx_ulpin_parcel_id ON ulpin_records (parcel_id);
CREATE INDEX IF NOT EXISTS idx_survey_parcel_id ON survey_numbers (parcel_id);
CREATE INDEX IF NOT EXISTS idx_survey_full_ref ON survey_numbers (full_survey_reference);

-- Supporting Spatial Layers
CREATE INDEX IF NOT EXISTS idx_land_use_parcel_id ON land_use (parcel_id);
CREATE INDEX IF NOT EXISTS idx_land_use_category ON land_use (land_use_category);
CREATE INDEX IF NOT EXISTS idx_roads_village_id ON roads (village_id);
CREATE INDEX IF NOT EXISTS idx_water_bodies_village_id ON water_bodies (village_id);
CREATE INDEX IF NOT EXISTS idx_utilities_parcel_id ON utilities (parcel_id);
CREATE INDEX IF NOT EXISTS idx_utilities_village_id ON utilities (village_id);
CREATE INDEX IF NOT EXISTS idx_restrictions_parcel_id ON land_restrictions (parcel_id);
CREATE INDEX IF NOT EXISTS idx_restrictions_type ON land_restrictions (restriction_type);
CREATE INDEX IF NOT EXISTS idx_restrictions_status ON land_restrictions (status);

-- Departmental Registries
CREATE INDEX IF NOT EXISTS idx_ownership_parcel_id ON ownership_records (parcel_id);
CREATE INDEX IF NOT EXISTS idx_ownership_ulpin ON ownership_records (simulated_ulpin);
CREATE INDEX IF NOT EXISTS idx_ownership_status ON ownership_records (ownership_status);
CREATE INDEX IF NOT EXISTS idx_ror_parcel_id ON ror_records (parcel_id);
CREATE INDEX IF NOT EXISTS idx_ror_primary_owner ON ror_records (primary_owner_id);
CREATE INDEX IF NOT EXISTS idx_registration_parcel_id ON property_registration (parcel_id);
CREATE INDEX IF NOT EXISTS idx_registration_deed_no ON property_registration (deed_number);
CREATE INDEX IF NOT EXISTS idx_registration_date ON property_registration (registration_date);
CREATE INDEX IF NOT EXISTS idx_tax_parcel_id ON property_tax (parcel_id);
CREATE INDEX IF NOT EXISTS idx_tax_status ON property_tax (payment_status);
CREATE INDEX IF NOT EXISTS idx_tax_financial_year ON property_tax (financial_year);
CREATE INDEX IF NOT EXISTS idx_mortgages_parcel_id ON mortgages_encumbrances (parcel_id);
CREATE INDEX IF NOT EXISTS idx_mortgages_status ON mortgages_encumbrances (encumbrance_status);
CREATE INDEX IF NOT EXISTS idx_mortgages_lender ON mortgages_encumbrances (lender_name);
CREATE INDEX IF NOT EXISTS idx_permits_parcel_id ON building_permits (parcel_id);
CREATE INDEX IF NOT EXISTS idx_permits_status ON building_permits (approval_status);
CREATE INDEX IF NOT EXISTS idx_audit_parcel_id ON audit_history (parcel_id);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_history (timestamp DESC);

-- =============================================================================
-- 3. TRIGRAM GIN INDEX FOR FUZZY TEXT SEARCH (Citizen & Owner Lookups)
-- =============================================================================
CREATE INDEX IF NOT EXISTS idx_ownership_name_trgm ON ownership_records USING GIN (owner_name gin_trgm_ops);

-- Analyze statistics for query optimizer
ANALYZE states;
ANALYZE districts;
ANALYZE villages;
ANALYZE parcels;
ANALYZE ulpin_records;
ANALYZE survey_numbers;
ANALYZE land_use;
ANALYZE roads;
ANALYZE water_bodies;
ANALYZE utilities;
ANALYZE land_restrictions;
ANALYZE ownership_records;
ANALYZE ror_records;
ANALYZE property_registration;
ANALYZE property_tax;
ANALYZE mortgages_encumbrances;
ANALYZE building_permits;
ANALYZE audit_history;
