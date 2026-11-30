"""
audit_module1.py
Comprehensive Verification & Audit Engine for Land Stack Module 1
"""

import sys
import os
import json
import hashlib
import py_compile
from pathlib import Path
import pandas as pd
import openpyxl
from shapely.geometry import shape

PROJECT_ROOT = Path("LandStack_Module1")
assert PROJECT_ROOT.exists(), "LandStack_Module1 directory not found!"

audit_results = {
    "project_overview": {},
    "inspected_files": [],
    "requirements_status": {},
    "record_counts": {},
    "script_execution": {},
    "geometry_validation": {},
    "ulpin_validation": {},
    "foreign_key_validation": {},
    "crs_and_metadata": {},
    "reproducibility": {},
    "missing_deliverables": [],
    "errors": [],
    "warnings": []
}

def log_err(msg):
    print(f"[ERROR] {msg}")
    audit_results["errors"].append(msg)

def log_warn(msg):
    print(f"[WARNING] {msg}")
    audit_results["warnings"].append(msg)

def log_info(msg):
    print(f"[INFO] {msg}")

# 1. Folder Structure Verification
expected_folders = [
    "01_Data_Acquisition/Administrative_Geography",
    "01_Data_Acquisition/Parcel_Data",
    "01_Data_Acquisition/Land_Use",
    "01_Data_Acquisition/Roads",
    "01_Data_Acquisition/Water_Bodies",
    "01_Data_Acquisition/Utilities",
    "01_Data_Acquisition/Survey_Records",
    "01_Data_Acquisition/Source_Documentation",
    "02_Synthetic_Departmental_Records/Ownership",
    "02_Synthetic_Departmental_Records/RoR",
    "02_Synthetic_Departmental_Records/Registration",
    "02_Synthetic_Departmental_Records/Property_Tax",
    "02_Synthetic_Departmental_Records/Mortgages",
    "02_Synthetic_Departmental_Records/Building_Permits",
    "02_Synthetic_Departmental_Records/Land_Restrictions",
    "02_Synthetic_Departmental_Records/Audit_History",
    "03_ULPIN_Simulation",
    "04_State_Mapping_Template",
    "05_Dataset_Inventory",
    "06_Initial_Data_Exploration/charts",
    "07_Data_Quality",
    "08_Generation_Scripts/individual_generation_scripts",
    "08_Generation_Scripts/logs",
    "docs"
]

print("--- AUDITING FOLDER STRUCTURE ---")
for f in expected_folders:
    p = PROJECT_ROOT / f
    if not p.exists() or not p.is_dir():
        log_err(f"Missing expected directory: {f}")
    else:
        log_info(f"Directory verified: {f}")

# 2. Inspecting all files
print("\n--- CATALOGING & INSPECTING ALL FILES ---")
all_files = list(PROJECT_ROOT.rglob("*"))
file_list = [f for f in all_files if f.is_file() and "__pycache__" not in str(f)]
print(f"Total non-cache files: {len(file_list)}")

for f in file_list:
    rel = str(f.relative_to(PROJECT_ROOT)).replace("\\", "/")
    size = f.stat().st_size
    audit_results["inspected_files"].append({
        "path": rel,
        "size_bytes": size,
        "extension": f.suffix.lower()
    })

# 3. Python Scripts Syntax and Compilation
print("\n--- COMPILING & AUDITING PYTHON SCRIPTS ---")
py_files = [f for f in file_list if f.suffix == ".py"]
for py_f in py_files:
    rel = str(py_f.relative_to(PROJECT_ROOT)).replace("\\", "/")
    try:
        py_compile.compile(str(py_f), doraise=True)
        audit_results["script_execution"][rel] = "COMPILES_SUCCESSFULLY"
        log_info(f"Script compiles cleanly: {rel}")
    except Exception as e:
        log_err(f"Python compilation failed for {rel}: {e}")
        audit_results["script_execution"][rel] = f"FAILED: {e}"

# 4. GeoJSON Integrity & Geometry Audit
print("\n--- AUDITING GEOJSON FILES & TOPOLOGY ---")
geojson_files = [f for f in file_list if f.suffix == ".geojson"]
total_geoms_checked = 0
total_invalid_geoms = 0

for gj_f in geojson_files:
    rel = str(gj_f.relative_to(PROJECT_ROOT)).replace("\\", "/")
    try:
        with open(gj_f, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("type") != "FeatureCollection":
            log_err(f"{rel} is not a valid FeatureCollection")
            continue
        feats = data.get("features", [])
        log_info(f"Inspecting {rel}: {len(feats)} features")
        
        invalid_count = 0
        geom_type_counts = {}
        for idx, feat in enumerate(feats):
            geom_dict = feat.get("geometry")
            if not geom_dict:
                log_err(f"{rel} Feature {idx} has missing geometry")
                invalid_count += 1
                continue
            g_type = geom_dict.get("type", "Unknown")
            geom_type_counts[g_type] = geom_type_counts.get(g_type, 0) + 1
            
            s_geom = shape(geom_dict)
            if s_geom.is_empty:
                log_err(f"{rel} Feature {idx} has empty geometry")
                invalid_count += 1
            if not s_geom.is_valid:
                log_err(f"{rel} Feature {idx} has invalid geometry (self-intersection/ring)")
                invalid_count += 1
            total_geoms_checked += 1
            
        audit_results["geometry_validation"][rel] = {
            "feature_count": len(feats),
            "invalid_count": invalid_count,
            "geom_types": geom_type_counts,
            "status": "VALID" if invalid_count == 0 else "INVALID"
        }
        total_invalid_geoms += invalid_count
    except Exception as e:
        log_err(f"Failed to parse GeoJSON {rel}: {e}")

print(f"Total geometries audited: {total_geoms_checked}, Invalid: {total_invalid_geoms}")

# 5. CSV Integrity, Nulls, and Record Counts
print("\n--- AUDITING CSV DATASETS & ROW COUNTS ---")
csv_files = [f for f in file_list if f.suffix == ".csv"]
dfs = {}

for csv_f in csv_files:
    rel = str(csv_f.relative_to(PROJECT_ROOT)).replace("\\", "/")
    try:
        df = pd.read_csv(csv_f)
        dfs[rel] = df
        row_c = len(df)
        audit_results["record_counts"][rel] = row_c
        null_counts = df.isnull().sum().to_dict()
        critical_nulls = {k: v for k, v in null_counts.items() if v > 0 and "payment_date" not in k and "release_date" not in k and "expiry_date" not in k and "approval_date" not in k}
        if critical_nulls:
            log_warn(f"{rel} has null values in fields: {critical_nulls}")
        else:
            log_info(f"{rel} verified ({row_c} rows, 0 unexpected nulls)")
    except Exception as e:
        log_err(f"Failed to read CSV {rel}: {e}")

# 6. Detailed Foreign Key Referential Integrity
print("\n--- AUDITING FOREIGN KEY REFERENTIAL INTEGRITY ---")
parcels_csv_key = "01_Data_Acquisition/Parcel_Data/parcel_attributes.csv"
if parcels_csv_key in dfs:
    df_p = dfs[parcels_csv_key]
    p_ids = set(df_p["parcel_id"])
    ulpins = set(df_p["simulated_ulpin"])
    
    fk_checks = [
        ("02_Synthetic_Departmental_Records/Ownership/ownership_records.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/RoR/ror_records.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Registration/property_registration.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Property_Tax/property_tax.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Mortgages/mortgages_encumbrances.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Building_Permits/building_permits.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Land_Restrictions/land_restrictions.csv", "parcel_id", "simulated_ulpin"),
        ("02_Synthetic_Departmental_Records/Audit_History/audit_history.csv", "parcel_id", "simulated_ulpin"),
        ("03_ULPIN_Simulation/ulpin_records.csv", "parcel_id", "ulpin"),
        ("01_Data_Acquisition/Survey_Records/survey_numbers.csv", "parcel_id", "simulated_ulpin"),
        ("01_Data_Acquisition/Land_Use/land_use.csv", "parcel_id", "simulated_ulpin")
    ]
    
    for tbl_path, p_col, u_col in fk_checks:
        if tbl_path in dfs:
            df_c = dfs[tbl_path]
            broken_p = df_c[~df_c[p_col].isin(p_ids)]
            broken_u = df_c[~df_c[u_col].isin(ulpins)] if u_col != "ulpin" else df_c[~df_c["ulpin"].isin(ulpins)]
            
            p_broken_c = len(broken_p)
            u_broken_c = len(broken_u)
            
            audit_results["foreign_key_validation"][tbl_path] = {
                "total_rows": len(df_c),
                "broken_parcel_fk": p_broken_c,
                "broken_ulpin_fk": u_broken_c,
                "status": "PASS" if (p_broken_c == 0 and u_broken_c == 0) else "FAIL"
            }
            if p_broken_c > 0 or u_broken_c > 0:
                log_err(f"Foreign key violations in {tbl_path}: parcel_id broken={p_broken_c}, ulpin broken={u_broken_c}")
            else:
                log_info(f"Foreign keys 100% valid for {tbl_path} ({len(df_c)} rows)")
else:
    log_err(f"Missing master parcel attributes file: {parcels_csv_key}")

# 7. Excel Workbooks & Inventory Sheets Audit
print("\n--- AUDITING EXCEL WORKBOOKS & SHEETS ---")
excel_files = [f for f in file_list if f.suffix == ".xlsx"]
for xl_f in excel_files:
    rel = str(xl_f.relative_to(PROJECT_ROOT)).replace("\\", "/")
    try:
        wb = openpyxl.load_workbook(xl_f, read_only=True)
        sheets = wb.sheetnames
        log_info(f"Excel {rel}: {len(sheets)} sheets: {sheets[:5]}...")
        if "module1_dataset_inventory.xlsx" in rel:
            assert len(sheets) == 21, f"Expected 21 sheets in inventory, got {len(sheets)}"
            log_info("Verified all 21 sheets in module1_dataset_inventory.xlsx!")
    except Exception as e:
        log_err(f"Error auditing Excel workbook {rel}: {e}")

# 8. Check Synthetic Authenticity & Disclaimers
print("\n--- AUDITING SYNTHETIC DATA AUTHENTICITY & DISCLAIMERS ---")
readme_p = PROJECT_ROOT / "README.md"
with open(readme_p, "r", encoding="utf-8") as f:
    readme_text = f.read()
assert "100% synthetic" in readme_text.lower() or "synthetic demonstration" in readme_text.lower(), "README lacks synthetic disclosure"
log_info("README contains required synthetic data authenticity disclaimer.")

# Save raw audit metrics
with open("audit_intermediate_results.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, indent=2)

print("\nAUDIT INSPECTION COMPLETED.")
print(f"Total Errors: {len(audit_results['errors'])}, Total Warnings: {len(audit_results['warnings'])}")