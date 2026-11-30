-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 06: Database Triggers, Temporal Tracking, and Cadastral Mutation Auditing
-- =============================================================================

SET search_path TO landstack, public;

-- =============================================================================
-- 1. TIMESTAMP AUTO-UPDATE TRIGGER FUNCTION
-- =============================================================================

CREATE OR REPLACE FUNCTION fn_update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_parcels_update_timestamp ON parcels;
CREATE TRIGGER trg_parcels_update_timestamp
    BEFORE UPDATE ON parcels
    FOR EACH ROW
    EXECUTE FUNCTION fn_update_timestamp();

-- =============================================================================
-- 2. CADASTRAL MUTATION & GEOMETRY AUDIT TRIGGER FUNCTION
-- Automatically logs any boundary alteration, subdivision, or status change to audit_history
-- =============================================================================

CREATE OR REPLACE FUNCTION fn_audit_parcel_mutation()
RETURNS TRIGGER AS $$
DECLARE
    op_type VARCHAR(30);
    old_val TEXT;
    new_val TEXT;
    reason VARCHAR(255);
BEGIN
    IF TG_OP = 'UPDATE' THEN
        -- Check if boundary or area or status changed
        IF NOT ST_Equals(OLD.geometry, NEW.geometry) OR OLD.area_sq_m <> NEW.area_sq_m OR OLD.record_status <> NEW.record_status THEN
            op_type := 'MUTATION';
            old_val := format('area: %s sq.m, status: %s, centroid: (%s, %s)', 
                              OLD.area_sq_m, OLD.record_status, OLD.centroid_latitude, OLD.centroid_longitude);
            new_val := format('area: %s sq.m, status: %s, centroid: (%s, %s)', 
                              NEW.area_sq_m, NEW.record_status, NEW.centroid_latitude, NEW.centroid_longitude);
            reason := 'Boundary mutation or cadastral record update';
            
            INSERT INTO audit_history (
                audit_id,
                parcel_id,
                simulated_ulpin,
                operation_type,
                table_name,
                old_value,
                new_value,
                modified_by,
                timestamp,
                change_reason,
                data_status,
                provenance
            ) VALUES (
                'AUD_' || substr(md5(random()::text || clock_timestamp()::text), 1, 12),
                NEW.parcel_id,
                NEW.simulated_ulpin,
                op_type,
                'parcels',
                old_val,
                new_val,
                SESSION_USER,
                CURRENT_TIMESTAMP,
                reason,
                'SYSTEM_GENERATED',
                'Automated PostgreSQL mutation audit trigger'
            );
        END IF;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        op_type := 'DELETE';
        old_val := format('area: %s sq.m, status: %s, ULPIN: %s', 
                          OLD.area_sq_m, OLD.record_status, OLD.simulated_ulpin);
        new_val := 'RECORD_PURGED';
        reason := 'Parcel record decommissioned or amalgamated';

        INSERT INTO audit_history (
            audit_id,
            parcel_id,
            simulated_ulpin,
            operation_type,
            table_name,
            old_value,
            new_value,
            modified_by,
            timestamp,
            change_reason,
            data_status,
            provenance
        ) VALUES (
            'AUD_' || substr(md5(random()::text || clock_timestamp()::text), 1, 12),
            OLD.parcel_id,
            OLD.simulated_ulpin,
            op_type,
            'parcels',
            old_val,
            new_val,
            SESSION_USER,
            CURRENT_TIMESTAMP,
            reason,
            'SYSTEM_GENERATED',
            'Automated PostgreSQL mutation audit trigger'
        );
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_parcels_mutation_audit ON parcels;
CREATE TRIGGER trg_parcels_mutation_audit
    AFTER UPDATE OR DELETE ON parcels
    FOR EACH ROW
    EXECUTE FUNCTION fn_audit_parcel_mutation();

-- =============================================================================
-- 3. UTILITY FUNCTION: REFRESH MATERIALIZED VIEWS
-- =============================================================================

CREATE OR REPLACE FUNCTION fn_refresh_land_use_summary()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY mv_district_land_use_summary;
    RAISE NOTICE 'Materialized view mv_district_land_use_summary refreshed successfully.';
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION fn_refresh_land_use_summary() IS 
'Executes concurrent non-blocking refresh of the district land use summary materialized view';
