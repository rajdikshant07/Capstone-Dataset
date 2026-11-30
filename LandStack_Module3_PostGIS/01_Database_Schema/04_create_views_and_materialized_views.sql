-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 04: Views and Materialized Views for Enterprise Integration
-- =============================================================================

SET search_path TO landstack, public;

-- Drop existing views
DROP MATERIALIZED VIEW IF EXISTS mv_district_land_use_summary CASCADE;
DROP VIEW IF EXISTS vw_statutory_restricted_parcels CASCADE;
DROP VIEW IF EXISTS vw_encumbered_parcels CASCADE;
DROP VIEW IF EXISTS vw_integrated_parcel_cadastre CASCADE;

-- =============================================================================
-- 1. INTEGRATED PARCEL CADASTRE VIEW (Single-Window Citizen / Officer View)
-- Joins Cadastre, ULPIN, Revenue RoR, Registration, Tax, & Encumbrance Status
-- =============================================================================

CREATE OR REPLACE VIEW vw_integrated_parcel_cadastre AS
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.state_id,
    p.state_name,
    p.district_id,
    p.district_name,
    p.village_id,
    p.village_name,
    p.survey_number,
    p.sub_survey_number,
    p.parcel_number,
    p.land_type,
    p.land_use_category,
    p.area_sq_m,
    p.area_hectares,
    p.perimeter_m,
    p.centroid_latitude,
    p.centroid_longitude,
    p.record_status,
    -- Aggregated Primary Owners
    COALESCE(own.primary_owner, 'Unassigned') AS primary_owner,
    COALESCE(own.total_co_owners, 0) AS total_co_owners,
    -- RoR Tenancy & Irrigation
    ror.tenure_type,
    ror.irrigation_status,
    ror.land_classification,
    -- Encumbrance Status
    CASE 
        WHEN enc.active_encumbrances > 0 THEN TRUE 
        ELSE FALSE 
    END AS is_encumbered,
    COALESCE(enc.active_encumbrances, 0) AS active_encumbrance_count,
    COALESCE(enc.total_loan_amount_inr, 0.00) AS total_mortgage_loan_inr,
    -- Tax Assessment
    COALESCE(tax.latest_tax_status, 'unknown') AS property_tax_status,
    COALESCE(tax.total_tax_payable_inr, 0.00) AS total_tax_payable_inr,
    -- Restrictions
    CASE 
        WHEN res.active_restrictions > 0 THEN TRUE 
        ELSE FALSE 
    END AS has_statutory_restriction,
    COALESCE(res.restriction_types, 'NONE') AS statutory_restriction_types,
    -- Spatial Geometry
    p.geometry
FROM parcels p
-- Join 1: Ownership summary
LEFT JOIN (
    SELECT 
        parcel_id,
        MIN(owner_name) AS primary_owner,
        COUNT(owner_id) AS total_co_owners
    FROM ownership_records
    WHERE ownership_status = 'active'
    GROUP BY parcel_id
) own ON p.parcel_id = own.parcel_id
-- Join 2: Record of Rights (RoR)
LEFT JOIN (
    SELECT DISTINCT ON (parcel_id)
        parcel_id,
        tenure_type,
        irrigation_status,
        land_classification
    FROM ror_records
    ORDER BY parcel_id, record_year DESC
) ror ON p.parcel_id = ror.parcel_id
-- Join 3: Mortgages / Encumbrances
LEFT JOIN (
    SELECT 
        parcel_id,
        COUNT(encumbrance_id) AS active_encumbrances,
        SUM(loan_amount_inr) AS total_loan_amount_inr
    FROM mortgages_encumbrances
    WHERE encumbrance_status = 'encumbered'
    GROUP BY parcel_id
) enc ON p.parcel_id = enc.parcel_id
-- Join 4: Property Tax
LEFT JOIN (
    SELECT DISTINCT ON (parcel_id)
        parcel_id,
        payment_status AS latest_tax_status,
        total_payable_inr AS total_tax_payable_inr
    FROM property_tax
    ORDER BY parcel_id, financial_year DESC
) tax ON p.parcel_id = tax.parcel_id
-- Join 5: Land Restrictions
LEFT JOIN (
    SELECT 
        parcel_id,
        COUNT(restriction_id) AS active_restrictions,
        STRING_AGG(DISTINCT restriction_type, ', ') AS restriction_types
    FROM land_restrictions
    WHERE status = 'active'
    GROUP BY parcel_id
) res ON p.parcel_id = res.parcel_id;

COMMENT ON VIEW vw_integrated_parcel_cadastre IS 'Consolidated 360-degree digital cadastre view for Citizen Portal and Officer Dashboard';

-- =============================================================================
-- 2. ENCUMBERED PARCELS VIEW (Banking & Financial Institutions)
-- =============================================================================

CREATE OR REPLACE VIEW vw_encumbered_parcels AS
SELECT 
    m.encumbrance_id,
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.state_name,
    p.district_name,
    p.village_name,
    p.survey_number,
    m.lender_name,
    m.loan_amount_inr,
    m.mortgage_date,
    m.charge_type,
    m.encumbrance_status,
    p.area_hectares,
    p.geometry
FROM mortgages_encumbrances m
JOIN parcels p ON m.parcel_id = p.parcel_id
WHERE m.encumbrance_status = 'encumbered';

COMMENT ON VIEW vw_encumbered_parcels IS 'Spatial view of parcels with active bank liens and mortgages to prevent fraudulent double-pledging';

-- =============================================================================
-- 3. STATUTORY RESTRICTED PARCELS VIEW (Town Planning & Environment)
-- =============================================================================

CREATE OR REPLACE VIEW vw_statutory_restricted_parcels AS
SELECT 
    r.restriction_id,
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.state_name,
    p.district_name,
    p.village_name,
    r.restriction_type,
    r.description,
    r.issuing_authority,
    r.effective_date,
    r.expiry_date,
    p.geometry
FROM land_restrictions r
JOIN parcels p ON r.parcel_id = p.parcel_id
WHERE r.status = 'active';

COMMENT ON VIEW vw_statutory_restricted_parcels IS 'Spatial view of parcels with statutory restrictions (CRZ, Defense Buffer, Forest Zone)';

-- =============================================================================
-- 4. MATERIALIZED VIEW: DISTRICT LAND USE SUMMARY (Executive GIS Dashboard)
-- =============================================================================

CREATE MATERIALIZED VIEW mv_district_land_use_summary AS
SELECT 
    ROW_NUMBER() OVER () AS summary_id,
    d.state_id,
    d.state_name,
    d.district_id,
    d.district_name,
    l.land_use_category,
    COUNT(p.parcel_id) AS total_parcels,
    ROUND(SUM(p.area_hectares), 4) AS total_area_hectares,
    ROUND(SUM(p.area_sq_m), 2) AS total_area_sq_m,
    ROUND(AVG(p.area_hectares), 4) AS avg_parcel_size_hectares,
    CURRENT_TIMESTAMP AS last_refreshed_at
FROM districts d
JOIN parcels p ON d.district_id = p.district_id
JOIN land_use l ON p.parcel_id = l.parcel_id
GROUP BY d.state_id, d.state_name, d.district_id, d.district_name, l.land_use_category
WITH DATA;

-- Create unique index to allow CONCURRENT refreshes without locking read queries
CREATE UNIQUE INDEX idx_mv_district_land_use_pk ON mv_district_land_use_summary (summary_id);
CREATE INDEX idx_mv_district_land_use_lookup ON mv_district_land_use_summary (state_id, district_id, land_use_category);

COMMENT ON MATERIALIZED VIEW mv_district_land_use_summary IS 'Materialized aggregate land use analytics across states and districts for instant dashboard KPIs';
