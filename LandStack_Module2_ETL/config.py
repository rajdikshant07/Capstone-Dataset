"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Configuration Module
"""

import os
from pathlib import Path

# Base directory of Module 2
MODULE2_DIR = Path(__file__).resolve().parent

# Base directory of Module 1 Frozen datasets
# Look in current workspace or parent workspace
potential_m1_paths = [
    MODULE2_DIR.parent / "MODULE_1_FREEZE",
    MODULE2_DIR.parent / "LandStack_Module1",
    Path("D:/LandStack/MODULE_1_FREEZE"),
    Path("D:/Study And Work/College/Seventh Semester/Capstone/MyRole/MODULE_1_FREEZE"),
]

MODULE1_DIR = None
for p in potential_m1_paths:
    if p.exists() and (p / "01_Data_Acquisition").exists():
        MODULE1_DIR = p
        break

if MODULE1_DIR is None:
    # Default fallback
    MODULE1_DIR = MODULE2_DIR.parent / "MODULE_1_FREEZE"

# Output directories
RAW_DATA_DIR = MODULE2_DIR / "01_Raw_Data"
EXTRACTED_DATA_DIR = MODULE2_DIR / "02_Extracted_Data"
PROFILED_DATA_DIR = MODULE2_DIR / "03_Profiled_Data"
CLEANED_TABULAR_DIR = MODULE2_DIR / "04_Cleaned_Tabular_Data"
CLEANED_GEOSPATIAL_DIR = MODULE2_DIR / "05_Cleaned_Geospatial_Data"
REJECTED_RECORDS_DIR = MODULE2_DIR / "06_Rejected_Records"
VALIDATION_REPORTS_DIR = MODULE2_DIR / "07_Validation_Reports"
VISUALISATIONS_DIR = MODULE2_DIR / "08_Visualisations" / "Charts"
SCRIPTS_DIR = MODULE2_DIR / "09_ETL_Scripts"
LOGS_DIR = MODULE2_DIR / "10_Logs"
DOCUMENTATION_DIR = MODULE2_DIR / "11_Documentation"
STUDY_MATERIAL_DIR = MODULE2_DIR / "12_Study_Material"
DELIVERABLES_DIR = MODULE2_DIR / "13_Final_Deliverables"

# Raw datasets mapping
DATASET_PATHS = {
    # Geospatial Datasets
    "states": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "states.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "states.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "state_id"
    },
    "districts": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "districts.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "districts.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "district_id"
    },
    "villages": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "villages.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Administrative_Geography" / "villages.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "village_id"
    },
    "parcels": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Parcel_Data" / "parcels.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Parcel_Data" / "parcels.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "parcel_id"
    },
    "land_use": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Land_Use" / "land_use.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Land_Use" / "land_use.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "land_use_id"
    },
    "roads": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Roads" / "roads.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Roads" / "roads.csv",
        "category": "geospatial",
        "expected_geom": ["LineString", "MultiLineString"],
        "id_col": "road_id"
    },
    "water_bodies": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Water_Bodies" / "water_bodies.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Water_Bodies" / "water_bodies.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon", "LineString"],
        "id_col": "waterbody_id"
    },
    "utilities": {
        "type": "geojson",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Utilities" / "utilities.geojson",
        "csv_path": MODULE1_DIR / "01_Data_Acquisition" / "Utilities" / "utilities.csv",
        "category": "geospatial",
        "expected_geom": ["Point", "LineString"],
        "id_col": "utility_id"
    },
    "land_restrictions": {
        "type": "geojson",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Land_Restrictions" / "land_restrictions.geojson",
        "csv_path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Land_Restrictions" / "land_restrictions.csv",
        "category": "geospatial",
        "expected_geom": ["Polygon", "MultiPolygon"],
        "id_col": "restriction_id"
    },
    # Tabular Datasets
    "survey_numbers": {
        "type": "csv",
        "path": MODULE1_DIR / "01_Data_Acquisition" / "Survey_Records" / "survey_numbers.csv",
        "category": "tabular",
        "id_col": "survey_id"
    },
    "ulpin_records": {
        "type": "csv",
        "path": MODULE1_DIR / "03_ULPIN_Simulation" / "ulpin_records.csv",
        "category": "tabular",
        "id_col": "ulpin"
    },
    "ownership_records": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Ownership" / "ownership_records.csv",
        "category": "tabular",
        "id_col": "owner_id"
    },
    "ror_records": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "RoR" / "ror_records.csv",
        "category": "tabular",
        "id_col": "ror_id"
    },
    "property_registration": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Registration" / "property_registration.csv",
        "category": "tabular",
        "id_col": "registration_id"
    },
    "property_tax": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Property_Tax" / "property_tax.csv",
        "category": "tabular",
        "id_col": "tax_id"
    },
    "mortgages_encumbrances": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Mortgages" / "mortgages_encumbrances.csv",
        "category": "tabular",
        "id_col": "encumbrance_id"
    },
    "building_permits": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Building_Permits" / "building_permits.csv",
        "category": "tabular",
        "id_col": "permit_id"
    },
    "audit_history": {
        "type": "csv",
        "path": MODULE1_DIR / "02_Synthetic_Departmental_Records" / "Audit_History" / "audit_history.csv",
        "category": "tabular",
        "id_col": "audit_id"
    }
}

# Coordinate Reference System Standards
STANDARD_GEOGRAPHIC_CRS = "EPSG:4326"  # WGS 84 (interchange standard)
STATE_PROJECTED_CRS = {
    "Maharashtra": {
        "primary": "EPSG:32643",    # WGS 84 / UTM zone 43N
        "eastern": "EPSG:32644",    # WGS 84 / UTM zone 44N (e.g. Nagpur region)
        "description": "UTM Zone 43N / 44N for precise metric cadastral measurements in Maharashtra"
    },
    "Punjab": {
        "primary": "EPSG:32643",    # WGS 84 / UTM zone 43N
        "description": "UTM Zone 43N for cadastral metrics in Punjab"
    },
    "Gujarat": {
        "primary": "EPSG:32643",    # WGS 84 / UTM zone 43N
        "description": "UTM Zone 43N for cadastral metrics in Gujarat"
    }
}

# Standardized Categories
STANDARD_LAND_USE_CATEGORIES = [
    "Agricultural",
    "Residential",
    "Commercial",
    "Industrial",
    "Government",
    "Forest",
    "Mixed Use",
    "Vacant Land"
]

STANDARD_STATES = [
    "Maharashtra",
    "Punjab",
    "Gujarat"
]

# Field Specific Rules for Missing Values
MANDATORY_IDENTIFIERS = [
    "parcel_id",
    "simulated_ulpin",
    "state_id",
    "district_id",
    "village_id"
]

PERMISSIBLE_CONDITIONAL_NULLS = {
    "property_tax": {
        "payment_date": {"condition_field": "payment_status", "permissible_values": ["Pending", "Overdue"]}
    },
    "mortgages_encumbrances": {
        "release_date": {"condition_field": "encumbrance_status", "permissible_values": ["Active"]}
    },
    "building_permits": {
        "approval_date": {"condition_field": "approval_status", "permissible_values": ["Pending Review"]}
    },
    "land_restrictions": {
        "expiry_date": {"condition_field": "restriction_type", "permissible_values": ["Forest Buffer", "Coastal Regulation Zone", "Heritage Buffer", "Waterbody Buffer"]}
    }
}

# Pipeline Execution Log
LOG_FILE = LOGS_DIR / "etl_pipeline.log"
