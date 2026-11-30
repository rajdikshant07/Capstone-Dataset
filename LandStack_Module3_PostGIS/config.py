"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Report 3: Geospatial Database and Data Engineering
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database & Infrastructure
Configuration Module
"""

import os
from pathlib import Path

# Base directory of Module 3
MODULE3_DIR = Path(__file__).resolve().parent

# Base directory of Module 2 Cleaned outputs
potential_m2_paths = [
    MODULE3_DIR.parent / "LandStack_Module2_ETL",
    Path("D:/LandStack/LandStack_Module2_ETL"),
    Path("D:/Study And Work/College/Seventh Semester/Capstone/MyRole/LandStack_Module2_ETL"),
]

MODULE2_DIR = None
for p in potential_m2_paths:
    if p.exists() and (p / "04_Cleaned_Tabular_Data").exists():
        MODULE2_DIR = p
        break

if MODULE2_DIR is None:
    MODULE2_DIR = MODULE3_DIR.parent / "LandStack_Module2_ETL"

# Clean data source paths
CLEAN_TABULAR_DIR = MODULE2_DIR / "04_Cleaned_Tabular_Data"
CLEAN_GEOSPATIAL_DIR = MODULE2_DIR / "05_Cleaned_Geospatial_Data"

# Output subdirectories
SCHEMA_DIR = MODULE3_DIR / "01_Database_Schema"
INGESTION_DIR = MODULE3_DIR / "02_Data_Ingestion"
SPATIAL_QUERIES_DIR = MODULE3_DIR / "03_Spatial_Queries"
QUERY_RESULTS_DIR = SPATIAL_QUERIES_DIR / "query_results"
VECTOR_TILES_DIR = MODULE3_DIR / "04_Vector_Tiles"
ERD_DIR = MODULE3_DIR / "05_ERD_and_Models"
DOCS_DIR = MODULE3_DIR / "06_Documentation"
STUDY_MATERIAL_DIR = MODULE3_DIR / "07_Study_Material"
DELIVERABLES_DIR = MODULE3_DIR / "08_Final_Deliverables"

# Database Connection Settings (PostgreSQL 16 + PostGIS 3.4)
DB_CONFIG = {
    "host": os.environ.get("POSTGRES_HOST", "localhost"),
    "port": int(os.environ.get("POSTGRES_PORT", 5432)),
    "database": os.environ.get("POSTGRES_DB", "landstack_db"),
    "user": os.environ.get("POSTGRES_USER", "postgres"),
    "password": os.environ.get("POSTGRES_PASSWORD", "postgres123"),
    "schema": os.environ.get("POSTGRES_SCHEMA", "landstack")
}

# Spatial Standards
SRID_INTERCHANGE = 4326     # WGS 84 geographic (lon, lat)
SRID_UTM_ZONE_43N = 32643   # WGS 84 / UTM zone 43N (meters)
SRID_UTM_ZONE_44N = 32644   # WGS 84 / UTM zone 44N (meters)
SRID_WEB_MERCATOR = 3857    # Web Mercator for tile rendering

# Master Table Inventory (18 Core Tables)
TABLE_REGISTRY = {
    # 1. Administrative Hierarchy
    "states": {
        "file": CLEAN_GEOSPATIAL_DIR / "Administrative_Geography" / "states.geojson",
        "format": "geojson",
        "pk": "state_id",
        "geom_type": "Polygon",
        "srid": 4326
    },
    "districts": {
        "file": CLEAN_GEOSPATIAL_DIR / "Administrative_Geography" / "districts.geojson",
        "format": "geojson",
        "pk": "district_id",
        "geom_type": "Polygon",
        "srid": 4326,
        "fk": {"state_id": "states.state_id"}
    },
    "villages": {
        "file": CLEAN_GEOSPATIAL_DIR / "Administrative_Geography" / "villages.geojson",
        "format": "geojson",
        "pk": "village_id",
        "geom_type": "Polygon",
        "srid": 4326,
        "fk": {"district_id": "districts.district_id", "state_id": "states.state_id"}
    },
    # 2. Master Cadastre & Identification
    "parcels": {
        "file": CLEAN_GEOSPATIAL_DIR / "Parcels" / "parcels.geojson",
        "format": "geojson",
        "pk": "parcel_id",
        "geom_type": "Polygon",
        "srid": 4326,
        "fk": {"village_id": "villages.village_id", "district_id": "districts.district_id", "state_id": "states.state_id"}
    },
    "ulpin_records": {
        "file": CLEAN_TABULAR_DIR / "ULPIN" / "simulated_ulpins.csv",
        "format": "csv",
        "pk": "ulpin",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "survey_numbers": {
        "file": CLEAN_TABULAR_DIR / "ULPIN" / "survey_numbers.csv",
        "format": "csv",
        "pk": "survey_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    # 3. Spatial Infrastructure & Restrictions
    "land_use": {
        "file": CLEAN_GEOSPATIAL_DIR / "Land_Use" / "land_use.geojson",
        "format": "geojson",
        "pk": "land_use_id",
        "geom_type": "Polygon",
        "srid": 4326,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "roads": {
        "file": CLEAN_GEOSPATIAL_DIR / "Roads" / "roads.geojson",
        "format": "geojson",
        "pk": "road_id",
        "geom_type": "LineString",
        "srid": 4326,
        "fk": {"village_id": "villages.village_id"}
    },
    "water_bodies": {
        "file": CLEAN_GEOSPATIAL_DIR / "Water_Bodies" / "water_bodies.geojson",
        "format": "geojson",
        "pk": "waterbody_id",
        "geom_type": "Geometry",
        "srid": 4326,
        "fk": {"village_id": "villages.village_id"}
    },
    "utilities": {
        "file": CLEAN_GEOSPATIAL_DIR / "Utilities" / "utilities.geojson",
        "format": "geojson",
        "pk": "utility_id",
        "geom_type": "Geometry",
        "srid": 4326,
        "fk": {"village_id": "villages.village_id", "parcel_id": "parcels.parcel_id"}
    },
    "land_restrictions": {
        "file": CLEAN_GEOSPATIAL_DIR / "Land_Restrictions" / "land_restrictions.geojson",
        "format": "geojson",
        "pk": "restriction_id",
        "geom_type": "Polygon",
        "srid": 4326,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    # 4. Departmental Registries
    "ownership_records": {
        "file": CLEAN_TABULAR_DIR / "Ownership" / "ownership_records.csv",
        "format": "csv",
        "pk": "owner_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "ror_records": {
        "file": CLEAN_TABULAR_DIR / "RoR" / "record_of_rights.csv",
        "format": "csv",
        "pk": "ror_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "property_registration": {
        "file": CLEAN_TABULAR_DIR / "Registration" / "property_registration.csv",
        "format": "csv",
        "pk": "registration_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "property_tax": {
        "file": CLEAN_TABULAR_DIR / "Property_Tax" / "property_tax.csv",
        "format": "csv",
        "pk": "tax_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "mortgages_encumbrances": {
        "file": CLEAN_TABULAR_DIR / "Mortgages" / "mortgages_encumbrances.csv",
        "format": "csv",
        "pk": "encumbrance_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "building_permits": {
        "file": CLEAN_TABULAR_DIR / "Building_Permits" / "building_permits.csv",
        "format": "csv",
        "pk": "permit_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    },
    "audit_history": {
        "file": CLEAN_TABULAR_DIR / "Audit_History" / "audit_history.csv",
        "format": "csv",
        "pk": "audit_id",
        "geom_type": None,
        "fk": {"parcel_id": "parcels.parcel_id"}
    }
}
