-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script: SPATIAL QUERY SUITE (10 Production Spatial Queries & Benchmarks)
-- =============================================================================

SET search_path TO landstack, public;

-- =============================================================================
-- QUERY 1: SINGLE-WINDOW ULPIN IDENTITY SEARCH & 360° CADASTRE DOSSIER
-- Business Case: Citizen enters 14-digit ULPIN to view complete land title, 
-- ownership, encumbrances, tax dues, and spatial boundary in one consolidated JSON.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT json_build_object(
    'ulpin', p.simulated_ulpin,
    'parcel_id', p.parcel_id,
    'location', json_build_object(
        'state', p.state_name,
        'district', p.district_name,
        'village', p.village_name,
        'survey_number', p.survey_number,
        'sub_survey_number', p.sub_survey_number
    ),
    'dimensions', json_build_object(
        'recorded_area_sq_m', p.area_sq_m,
        'area_hectares', p.area_hectares,
        'perimeter_m', p.perimeter_m,
        'centroid', json_build_object('lat', p.centroid_latitude, 'lon', p.centroid_longitude)
    ),
    'land_use', json_build_object(
        'category', lu.land_use_category,
        'subcategory', lu.land_use_subcategory,
        'confidence_score', lu.confidence_score
    ),
    'owners', (
        SELECT json_agg(json_build_object(
            'owner_id', o.owner_id,
            'name', o.owner_name,
            'share_pct', o.ownership_percentage,
            'type', o.ownership_type,
            'status', o.ownership_status
        ))
        FROM ownership_records o
        WHERE o.parcel_id = p.parcel_id
    ),
    'ror_extract', (
        SELECT json_build_object(
            'ror_id', r.ror_id,
            'tenure_type', r.tenure_type,
            'irrigation_status', r.irrigation_status,
            'land_classification', r.land_classification,
            'record_year', r.record_year
        )
        FROM ror_records r
        WHERE r.parcel_id = p.parcel_id
        ORDER BY r.record_year DESC LIMIT 1
    ),
    'mortgages', (
        SELECT json_agg(json_build_object(
            'encumbrance_id', m.encumbrance_id,
            'lender', m.lender_name,
            'loan_amount_inr', m.loan_amount_inr,
            'status', m.encumbrance_status,
            'mortgage_date', m.mortgage_date
        ))
        FROM mortgages_encumbrances m
        WHERE m.parcel_id = p.parcel_id
    ),
    'property_tax', (
        SELECT json_build_object(
            'financial_year', t.financial_year,
            'taxable_value_inr', t.taxable_value_inr,
            'total_payable_inr', t.total_payable_inr,
            'payment_status', t.payment_status
        )
        FROM property_tax t
        WHERE t.parcel_id = p.parcel_id
        ORDER BY t.financial_year DESC LIMIT 1
    ),
    'geojson_geometry', ST_AsGeoJSON(p.geometry)::json
) AS cadastre_dossier
FROM parcels p
LEFT JOIN land_use lu ON p.parcel_id = lu.parcel_id
WHERE p.simulated_ulpin = 'ULP_MH_PUN_000001';

-- =============================================================================
-- QUERY 2: UTILITY INFRASTRUCTURE PROXIMITY BUFFER ANALYSIS (ST_DWithin)
-- Business Case: Identify agricultural parcels located within 50 meters of 
-- power transmission lines or pipelines to enforce safety clearance easements.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.village_name,
    p.land_use_category,
    p.area_hectares,
    u.utility_id,
    u.utility_type,
    u.operational_status,
    ROUND(ST_Distance(p.geometry::geography, u.geometry::geography)::numeric, 2) AS distance_meters
FROM parcels p
JOIN utilities u 
    ON ST_DWithin(p.geometry::geography, u.geometry::geography, 50.0)
WHERE p.land_use_category = 'Agricultural'
  AND u.operational_status = 'Active'
ORDER BY distance_meters ASC
LIMIT 100;

-- =============================================================================
-- QUERY 3: STATUTORY RESTRICTION OVERLAY INTERSECTION (ST_Intersects)
-- Business Case: Screen parcels intersecting with environmental, forest, or 
-- coastal buffers and calculate exact overlapping encroachment area in sq.m.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.state_name,
    p.district_name,
    p.village_name,
    p.survey_number,
    p.area_sq_m AS total_parcel_area_sq_m,
    r.restriction_id,
    r.restriction_type,
    r.issuing_authority,
    ROUND(ST_Area(ST_Intersection(p.geometry, r.geometry)::geography)::numeric, 2) AS restriction_overlap_sq_m,
    ROUND((ST_Area(ST_Intersection(p.geometry, r.geometry)::geography) / p.area_sq_m * 100.0)::numeric, 2) AS overlap_percentage
FROM parcels p
JOIN land_restrictions r 
    ON ST_Intersects(p.geometry, r.geometry)
WHERE r.status = 'active'
ORDER BY restriction_overlap_sq_m DESC
LIMIT 100;

-- =============================================================================
-- QUERY 4: GEODETIC ELLIPSOIDAL AREA DISCREPANCY DETECTION
-- Business Case: Cadastral Quality Assurance: Compare tabular attribute area
-- against true geodetic area calculated on WGS 84 ellipsoid (ST_Area geography).
-- Flags parcels with > 2.0% area discrepancies indicative of survey distortions.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    parcel_id,
    simulated_ulpin AS ulpin,
    state_name,
    district_name,
    village_name,
    survey_number,
    area_sq_m AS recorded_attribute_area_sq_m,
    ROUND(ST_Area(geometry::geography)::numeric, 2) AS calculated_geodetic_area_sq_m,
    ROUND(ABS(area_sq_m - ST_Area(geometry::geography))::numeric, 2) AS variance_sq_m,
    ROUND((ABS(area_sq_m - ST_Area(geometry::geography)) / area_sq_m * 100.0)::numeric, 3) AS discrepancy_pct
FROM parcels
WHERE ABS(area_sq_m - ST_Area(geometry::geography)) / area_sq_m > 0.02
ORDER BY discrepancy_pct DESC
LIMIT 50;

-- =============================================================================
-- QUERY 5: DISTRICT LAND USE & CLASSIFICATION AGGREGATION
-- Business Case: Macro-level land governance analytics: aggregates total parcel
-- count, total hectarage, and mean parcel size by district and land use category.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    d.state_name,
    d.district_name,
    lu.land_use_category,
    COUNT(p.parcel_id) AS total_parcels,
    ROUND(SUM(p.area_hectares), 2) AS total_area_hectares,
    ROUND(AVG(p.area_hectares), 3) AS avg_parcel_size_hectares,
    ROUND(MIN(p.area_hectares), 3) AS min_parcel_size_hectares,
    ROUND(MAX(p.area_hectares), 3) AS max_parcel_size_hectares
FROM districts d
JOIN parcels p ON d.district_id = p.district_id
JOIN land_use lu ON p.parcel_id = lu.parcel_id
GROUP BY d.state_name, d.district_name, lu.land_use_category
ORDER BY d.state_name, d.district_name, total_area_hectares DESC;

-- =============================================================================
-- QUERY 6: FINANCIAL DUE DILIGENCE & BANK MORTGAGE LIEN CLEARANCE
-- Business Case: Lending bank checks whether any parcel within a project 
-- area has active mortgage liens or charges to prevent loan fraud.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.state_name,
    p.district_name,
    p.village_name,
    p.survey_number,
    own.owner_name AS registered_owner,
    m.lender_name,
    m.loan_amount_inr,
    m.mortgage_date,
    m.encumbrance_status,
    m.charge_type,
    p.area_hectares
FROM parcels p
JOIN ownership_records own ON p.parcel_id = own.parcel_id AND own.ownership_status = 'active'
JOIN mortgages_encumbrances m ON p.parcel_id = m.parcel_id
WHERE m.encumbrance_status = 'encumbered'
  AND p.district_id = 'MH_PUN'
ORDER BY m.loan_amount_inr DESC
LIMIT 50;

-- =============================================================================
-- QUERY 7: ROAD ACCESS & CONNECTIVITY FOR RURAL PARCELS (Landlocked Parcels)
-- Business Case: Identify parcels lacking direct physical road access (distance
-- to nearest road > 15 meters) for rural development planning and right-of-way.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.village_name,
    p.survey_number,
    p.land_use_category,
    p.area_hectares,
    ROUND(MIN(ST_Distance(p.geometry::geography, r.geometry::geography))::numeric, 2) AS min_dist_to_road_m
FROM parcels p
CROSS JOIN LATERAL (
    SELECT geometry 
    FROM roads r 
    WHERE r.village_id = p.village_id
    ORDER BY p.geometry <-> r.geometry
    LIMIT 1
) r
GROUP BY p.parcel_id, p.simulated_ulpin, p.village_name, p.survey_number, p.land_use_category, p.area_hectares
HAVING MIN(ST_Distance(p.geometry::geography, r.geometry::geography)) > 15.0
ORDER BY min_dist_to_road_m DESC
LIMIT 50;

-- =============================================================================
-- QUERY 8: VILLAGE CADASTRE ENCLOSURE & TOPOLOGY VALIDATION
-- Business Case: Quality control audit to detect any parcel boundary crossing
-- or bleeding outside its administrative village boundary (ST_Within).
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    p.parcel_id,
    p.simulated_ulpin AS ulpin,
    p.village_id,
    p.village_name,
    v.village_name AS boundary_village_name,
    ROUND(p.area_hectares, 4) AS parcel_hectares,
    ST_Within(p.geometry, v.geometry) AS is_strictly_enclosed,
    ROUND((ST_Area(ST_Difference(p.geometry, v.geometry)::geography))::numeric, 2) AS spillover_area_sq_m
FROM parcels p
JOIN villages v ON p.village_id = v.village_id
WHERE NOT ST_Within(p.geometry, v.geometry)
ORDER BY spillover_area_sq_m DESC
LIMIT 50;

-- =============================================================================
-- QUERY 9: SPATIAL DENSITY & BUILDING PERMIT ABSORPTION ANALYSIS
-- Business Case: Identify villages undergoing rapid construction and urban sprawl
-- by computing approved construction area per hectare of cadastral land.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    v.state_name,
    v.district_name,
    v.village_id,
    v.village_name,
    COUNT(DISTINCT p.parcel_id) AS total_parcels,
    COUNT(DISTINCT bp.permit_id) AS total_approved_permits,
    ROUND(SUM(p.area_hectares), 2) AS total_village_hectares,
    ROUND(SUM(bp.proposed_construction_area_sq_m), 2) AS total_built_up_area_sq_m,
    ROUND((SUM(bp.proposed_construction_area_sq_m) / NULLIF(SUM(p.area_hectares), 0))::numeric, 2) AS built_density_sq_m_per_hectare
FROM villages v
JOIN parcels p ON v.village_id = p.village_id
LEFT JOIN building_permits bp ON p.parcel_id = bp.parcel_id AND bp.approval_status = 'approved'
GROUP BY v.state_name, v.district_name, v.village_id, v.village_name
HAVING COUNT(bp.permit_id) > 0
ORDER BY built_density_sq_m_per_hectare DESC
LIMIT 25;

-- =============================================================================
-- QUERY 10: CADASTRAL MUTATION HISTORY & TEMPORAL AUDIT TRAIL
-- Business Case: Sub-Registrar / Revenue Court retrieves complete historic 
-- mutation ledger and ownership evolution for a disputed parcel.
-- =============================================================================
EXPLAIN (ANALYZE, BUFFERS, TIMING)
SELECT 
    ah.audit_id,
    ah.parcel_id,
    ah.simulated_ulpin AS ulpin,
    ah.operation_type,
    ah.table_name,
    ah.old_value,
    ah.new_value,
    ah.modified_by,
    ah.timestamp,
    ah.change_reason
FROM audit_history ah
WHERE ah.parcel_id = 'PRC_MH_PUN_001_0001'
ORDER BY ah.timestamp DESC;
