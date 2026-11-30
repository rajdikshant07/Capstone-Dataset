-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script: Dedicated pg_tileserv Vector Tile Functions
-- =============================================================================

SET search_path TO landstack, public;

-- 1. Microservice Vector Tile Function for Parcels
CREATE OR REPLACE FUNCTION landstack.parcels_tile(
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

    WITH mvtgeom AS (
        SELECT 
            p.parcel_id,
            p.simulated_ulpin AS ulpin,
            p.survey_number,
            p.land_use_category,
            p.area_hectares,
            p.village_name,
            p.district_name,
            p.state_name,
            COALESCE(own.primary_owner, 'Unassigned') AS owner_name,
            COALESCE(enc.is_encumbered, false) AS is_encumbered,
            ST_AsMVTGeom(
                CASE 
                    WHEN z < 13 THEN ST_SimplifyPreserveTopology(ST_Transform(p.geometry, 3857), 5.0)
                    ELSE ST_Transform(p.geometry, 3857)
                END,
                bounds, 
                4096, 
                256, 
                true
            ) AS geom
        FROM landstack.parcels p
        LEFT JOIN (
            SELECT parcel_id, MIN(owner_name) AS primary_owner
            FROM landstack.ownership_records
            WHERE ownership_status = 'active'
            GROUP BY parcel_id
        ) own ON p.parcel_id = own.parcel_id
        LEFT JOIN (
            SELECT parcel_id, true AS is_encumbered
            FROM landstack.mortgages_encumbrances
            WHERE encumbrance_status = 'encumbered'
            GROUP BY parcel_id
        ) enc ON p.parcel_id = enc.parcel_id
        WHERE ST_Transform(p.geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtgeom.*, 'parcels', 4096, 'geom', 'parcel_id')
    INTO mvt
    FROM mvtgeom
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;

-- 2. Microservice Vector Tile Function for Roads & Infrastructure
CREATE OR REPLACE FUNCTION landstack.roads_tile(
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

    WITH mvtgeom AS (
        SELECT 
            road_id,
            road_name,
            road_category,
            road_surface,
            road_width_m,
            ST_AsMVTGeom(ST_Transform(geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM landstack.roads
        WHERE ST_Transform(geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtgeom.*, 'roads', 4096, 'geom', 'road_id')
    INTO mvt
    FROM mvtgeom
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;

-- 3. Microservice Vector Tile Function for Environmental & Coastal Restrictions
CREATE OR REPLACE FUNCTION landstack.restrictions_tile(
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

    WITH mvtgeom AS (
        SELECT 
            restriction_id,
            parcel_id,
            simulated_ulpin AS ulpin,
            restriction_type,
            issuing_authority,
            status,
            ST_AsMVTGeom(ST_Transform(geometry, 3857), bounds, 4096, 256, true) AS geom
        FROM landstack.land_restrictions
        WHERE ST_Transform(geometry, 3857) && bounds
    )
    SELECT ST_AsMVT(mvtgeom.*, 'restrictions', 4096, 'geom', 'restriction_id')
    INTO mvt
    FROM mvtgeom
    WHERE geom IS NOT NULL;

    RETURN mvt;
END;
$$ LANGUAGE plpgsql STABLE PARALLEL SAFE;
