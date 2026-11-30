-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 05: Mapbox Vector Tile (MVT) Server Functions (pg_tileserv / Martin Integration)
-- =============================================================================

SET search_path TO landstack, public;

-- =============================================================================
-- FUNCTION 1: DYNAMIC PARCEL VECTOR TILES (mvt_parcels)
-- Serves cadastral boundaries with zoom-dependent simplification and rich attributes
-- =============================================================================

CREATE OR REPLACE FUNCTION mvt_parcels(
    z integer,
    x integer,
    y integer
)
RETURNS bytea AS $$
DECLARE
    bounds geometry;
    mvt bytea;
    pixel_tolerance double precision;
BEGIN
    -- 1. Calculate tile bounding box in EPSG:3857 (Web Mercator)
    bounds := ST_TileEnvelope(z, x, y);
    
    -- 2. Calculate pixel tolerance for geometry simplification based on zoom level
    -- Zoom 0-11: Highly simplified / centroids; Zoom 12-14: moderate simplification; Zoom 15+: full geometry
    pixel_tolerance := (ST_XMax(bounds) - ST_XMin(bounds)) / 512.0;

    -- 3. Query, transform, clip, and pack parcels into protobuf MVT
    WITH mvtdata AS (
        SELECT 
            p.parcel_id,
            p.simulated_ulpin AS ulpin,
            p.survey_number,
            p.land_use_category,
            p.area_hectares,
            p.state_name,
            p.district_name,
            p.village_name,
            p.record_status,
            COALESCE(own.primary_owner, 'Unassigned') AS primary_owner,
            COALESCE(enc.is_encumbered, false) AS is_encumbered,
            -- Clip and transform geometry to tile coordinate space (4096 x 4096)
            ST_AsMVTGeom(
                CASE 
                    WHEN z < 14 THEN ST_SimplifyPreserveTopology(ST_Transform(p.geometry, 3857), pixel_tolerance * 1.5)
                    ELSE ST_Transform(p.geometry, 3857)
                END,
                bounds,
                4096,
                256,
                true
            ) AS geom
        FROM parcels p
        LEFT JOIN (
            SELECT parcel_id, MIN(owner_name) AS primary_owner
            FROM ownership_records
            WHERE ownership_status = 'active'
            GROUP BY parcel_id
        ) own ON p.parcel_id = own.parcel_id
        LEFT JOIN (
            SELECT parcel_id, true AS is_encumbered
            FROM mortgages_encumbrances
            WHERE encumbrance_status = 'encumbered'
            GROUP BY parcel_id
        ) enc ON p.parcel_id = enc.parcel_id
        WHERE ST_Transform(p.geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtdata.*, 'parcels', 4096, 'geom', 'parcel_id')
    INTO mvt
    FROM mvtdata
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;

COMMENT ON FUNCTION mvt_parcels(integer, integer, integer) IS 
'Dynamic Vector Tile endpoint for cadastral parcels with property owner and encumbrance flags (Compatible with pg_tileserv and MapLibre GL)';

-- =============================================================================
-- FUNCTION 2: INFRASTRUCTURE & ROADS VECTOR TILES (mvt_infrastructure)
-- =============================================================================

CREATE OR REPLACE FUNCTION mvt_infrastructure(
    z integer,
    x integer,
    y integer
)
RETURNS bytea AS $$
DECLARE
    bounds geometry;
    mvt bytea;
BEGIN
    bounds := ST_TileEnvelope(z, x, y);

    WITH mvtdata AS (
        -- Roads layer
        SELECT 
            r.road_id AS id,
            r.road_name AS name,
            r.road_category AS category,
            'road' AS feature_type,
            r.road_width_m AS metric_dimension,
            ST_AsMVTGeom(ST_Transform(r.geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM roads r
        WHERE ST_Transform(r.geometry, 3857) && bounds

        UNION ALL

        -- Water bodies layer
        SELECT 
            w.waterbody_id AS id,
            w.waterbody_name AS name,
            w.waterbody_type AS category,
            'water' AS feature_type,
            w.approx_area_sq_m AS metric_dimension,
            ST_AsMVTGeom(ST_Transform(w.geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM water_bodies w
        WHERE ST_Transform(w.geometry, 3857) && bounds

        UNION ALL

        -- Utilities layer
        SELECT 
            u.utility_id AS id,
            u.utility_type AS name,
            u.operational_status AS category,
            'utility' AS feature_type,
            u.installation_year::numeric AS metric_dimension,
            ST_AsMVTGeom(ST_Transform(u.geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM utilities u
        WHERE ST_Transform(u.geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtdata.*, 'infrastructure', 4096, 'geom', 'id')
    INTO mvt
    FROM mvtdata
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;

COMMENT ON FUNCTION mvt_infrastructure(integer, integer, integer) IS 
'Dynamic Vector Tile endpoint combining roads, water bodies, and public utilities';

-- =============================================================================
-- FUNCTION 3: RESTRICTIONS & REGULATORY OVERLAYS (mvt_restrictions)
-- =============================================================================

CREATE OR REPLACE FUNCTION mvt_restrictions(
    z integer,
    x integer,
    y integer
)
RETURNS bytea AS $$
DECLARE
    bounds geometry;
    mvt bytea;
BEGIN
    bounds := ST_TileEnvelope(z, x, y);

    WITH mvtdata AS (
        SELECT 
            r.restriction_id,
            r.parcel_id,
            r.simulated_ulpin AS ulpin,
            r.restriction_type,
            r.issuing_authority,
            r.status,
            ST_AsMVTGeom(ST_Transform(r.geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM land_restrictions r
        WHERE ST_Transform(r.geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtdata.*, 'restrictions', 4096, 'geom', 'restriction_id')
    INTO mvt
    FROM mvtdata
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;

COMMENT ON FUNCTION mvt_restrictions(integer, integer, integer) IS 
'Dynamic Vector Tile endpoint for environmental, coastal, and statutory land restrictions';
