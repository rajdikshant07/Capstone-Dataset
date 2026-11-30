-- =============================================================================
-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
-- Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
-- Script 07: MASTER DATABASE INITIALIZATION SCRIPT (Consolidated DDL)
-- =============================================================================

\echo '============================================================================='
\echo '  LAND STACK: INITIALIZING POSTGRESQL 16 + POSTGIS 3.4 MASTER SCHEMA'
\echo '============================================================================='

BEGIN;

-- 1. Extensions, Schemas, and Roles
\echo '>> [1/6] Installing PostGIS extensions and configuring RBAC roles...'
\ir 01_create_extensions_and_roles.sql

-- 2. DDL Tables, Geometry Columns, and Constraints
\echo '>> [2/6] Creating 18 enterprise tables, geometry columns, and constraints...'
\ir 02_create_tables_and_constraints.sql

-- 3. Spatial GiST Indexes and Relational B-Tree Indexes
\echo '>> [3/6] Building GiST 2D spatial indexes and B-Tree relational keys...'
\ir 03_create_indexes_spatial_gist.sql

-- 4. Enterprise Integration Views and Materialized Views
\echo '>> [4/6] Creating integrated parcel views and materialized analytics...'
\ir 04_create_views_and_materialized_views.sql

-- 5. Vector Tile (MVT) Functions
\echo '>> [5/6] Deploying dynamic vector tile functions (pg_tileserv / Martin)...'
\ir 05_create_tile_functions_mvt.sql

-- 6. Mutation Audit Triggers and Temporal Automation
\echo '>> [6/6] Attaching cadastral mutation triggers and audit tracking...'
\ir 06_create_triggers_and_audit.sql

COMMIT;

\echo '============================================================================='
\echo '  LAND STACK DATABASE SCHEMA INITIALIZED SUCCESSFULLY!'
\echo '============================================================================='
