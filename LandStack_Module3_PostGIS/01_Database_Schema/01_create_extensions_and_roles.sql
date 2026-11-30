-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 01: Extensions, Schemas, and Role-Based Access Control (RBAC)
-- =============================================================================

-- 1. Enable PostGIS Core and Supporting Extensions
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Verify PostGIS installation
DO $$
BEGIN
    RAISE NOTICE 'PostGIS Version: %', postgis_full_version();
END $$;

-- 2. Create LandStack Application Schema
CREATE SCHEMA IF NOT EXISTS landstack;

-- Set search_path for current and future sessions
SET search_path TO landstack, public;
ALTER DATABASE current_database() SET search_path TO landstack, public;

-- 3. Role-Based Access Control (RBAC) Setup
-- Role: Administrator (Full DDL, DML, Maintenance)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'landstack_admin') THEN
        CREATE ROLE landstack_admin WITH LOGIN PASSWORD 'Admin@LandStack2026';
    END IF;
END $$;

-- Role: Application Service (DML read/write for Backend APIs - Member 4)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'landstack_app') THEN
        CREATE ROLE landstack_app WITH LOGIN PASSWORD 'App@LandStack2026';
    END IF;
END $$;

-- Role: Vector Tile Service (Read-Only for pg_tileserv / Martin / Member 5)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'landstack_viewer') THEN
        CREATE ROLE landstack_viewer WITH LOGIN PASSWORD 'Viewer@LandStack2026';
    END IF;
END $$;

-- Grant Schema Usage
GRANT USAGE, CREATE ON SCHEMA landstack TO landstack_admin;
GRANT USAGE ON SCHEMA landstack TO landstack_app;
GRANT USAGE ON SCHEMA landstack TO landstack_viewer;

-- Default Privileges
ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT ALL ON TABLES TO landstack_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO landstack_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT SELECT ON TABLES TO landstack_viewer;

ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT ALL ON SEQUENCES TO landstack_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT USAGE, SELECT ON SEQUENCES TO landstack_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA landstack GRANT SELECT ON SEQUENCES TO landstack_viewer;

COMMENT ON SCHEMA landstack IS 'Core enterprise schema for Land Stack digital public infrastructure';
