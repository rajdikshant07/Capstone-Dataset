"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Stage 03: Missing Value Detection and Standardised Handling
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
import pandas as pd
import geopandas as gpd
import numpy as np

# Add parent to path for config import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

def detect_and_handle_missing_values():
    """Detects and handles missing values across all 18 datasets using field-specific rules."""
    start_time = time.time()
    print("=" * 80)
    print("LAND STACK ETL - STAGE 03: MISSING VALUE DETECTION & HANDLING")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    handling_logs = []
    rejected_missing = []
    missing_summary = []

    # Directories
    val_dq_dir = config.VALIDATION_REPORTS_DIR / "Data_Quality"
    val_dq_dir.mkdir(parents=True, exist_ok=True)
    rej_mv_dir = config.REJECTED_RECORDS_DIR / "Missing_Values"
    rej_mv_dir.mkdir(parents=True, exist_ok=True)

    for name, meta in config.DATASET_PATHS.items():
        file_path = meta["path"]
        is_geo = meta["type"] == "geojson"
        
        if is_geo:
            df = gpd.read_file(file_path)
        else:
            df = pd.read_csv(file_path)

        id_col = meta.get("id_col", df.columns[0])
        total_rows = len(df)
        dataset_missing_cells = 0

        # Check each column
        for col in df.columns:
            if col == "geometry":
                # Check empty or null geometries
                null_geom_count = int(df.geometry.is_empty.sum() + df.geometry.isnull().sum())
                if null_geom_count > 0:
                    dataset_missing_cells += null_geom_count
                    for idx, row in df[df.geometry.isnull() | df.geometry.is_empty].iterrows():
                        rej_rec = {
                            "dataset_name": name,
                            "record_id": str(row.get(id_col, idx)),
                            "field_name": "geometry",
                            "error_category": "MISSING_GEOMETRY",
                            "error_description": "Geometry is null or empty shape",
                            "validation_rule": "GEOMETRY_NOT_NULL",
                            "processing_stage": "03_handle_missing_values",
                            "timestamp": datetime.now().isoformat(),
                            "resolution_status": "QUARANTINED",
                            "suggested_correction": "Re-acquire polygon vertices or cadastral survey"
                        }
                        rejected_missing.append(rej_rec)
                continue

            # Detect nulls, empty strings, whitespace, placeholder tokens
            series = df[col]
            # Replace whitespace-only strings with NA
            if series.dtype == "object":
                is_blank = series.astype(str).str.strip().isin(["", "NULL", "None", "nan", "NaN", "N/A"])
                # Exclude legitimate initial creation string if any
                null_mask = series.isnull() | (is_blank & ~series.astype(str).str.contains("Initial Record Creation", case=False, na=False))
            else:
                null_mask = series.isnull()

            null_count = int(null_mask.sum())
            if null_count > 0:
                dataset_missing_cells += null_count
                null_pct = round((null_count / total_rows) * 100, 2)

                # Determine rule
                is_mandatory = col in config.MANDATORY_IDENTIFIERS or col == id_col
                is_conditional = (name in config.PERMISSIBLE_CONDITIONAL_NULLS and 
                                  col in config.PERMISSIBLE_CONDITIONAL_NULLS[name])

                if is_mandatory:
                    rule_name = "MANDATORY_FIELD_REQUIRED"
                    action = "REJECT_AND_QUARANTINE"
                    for idx, row in df[null_mask].iterrows():
                        rej_rec = {
                            "dataset_name": name,
                            "record_id": str(row.get(id_col, idx)),
                            "field_name": col,
                            "error_category": "MISSING_MANDATORY_IDENTIFIER",
                            "error_description": f"Mandatory field '{col}' is null or blank",
                            "validation_rule": rule_name,
                            "processing_stage": "03_handle_missing_values",
                            "timestamp": datetime.now().isoformat(),
                            "resolution_status": "REJECTED",
                            "suggested_correction": "Quarantine record until valid identifier is issued"
                        }
                        rejected_missing.append(rej_rec)
                elif is_conditional:
                    rule_name = "CONDITIONAL_NULL_PERMISSIBLE"
                    action = "PRESERVED_AS_CANONICAL_NULL"
                    cond_info = config.PERMISSIBLE_CONDITIONAL_NULLS[name][col]
                    cond_col = cond_info["condition_field"]
                    perm_vals = cond_info["permissible_values"]
                    
                    # Verify condition matches
                    matching_cond = df[null_mask][cond_col].isin(perm_vals).all()
                    explanation = (f"Field '{col}' is conditionally null when '{cond_col}' is in {perm_vals} "
                                   f"(Status verification: {'PASSED' if matching_cond else 'DISCREPANCY'}).")
                else:
                    rule_name = "OPTIONAL_FIELD_NULL"
                    action = "PRESERVED_AS_CANONICAL_NULL"
                    explanation = f"Optional field '{col}' contains {null_count} nulls; preserved without synthetic fabrication."

                log_entry = {
                    "dataset_name": name,
                    "column_name": col,
                    "null_count": null_count,
                    "null_percentage": null_pct,
                    "rule_applied": rule_name,
                    "handling_action": action,
                    "explanation": explanation if not is_mandatory else f"Quarantined {null_count} records",
                    "timestamp": datetime.now().isoformat()
                }
                handling_logs.append(log_entry)

        missing_summary.append({
            "dataset_name": name,
            "total_records": total_rows,
            "total_columns": len(df.columns),
            "total_null_cells": dataset_missing_cells,
            "null_percentage": round((dataset_missing_cells / (total_rows * len(df.columns))) * 100, 3) if total_rows > 0 else 0,
            "status": "VALIDATED_WITH_RULES"
        })
        print(f"Dataset [{name:22s}]: {dataset_missing_cells:,} null cells handled under business rules.")

    # Save missing values handling log
    log_df = pd.DataFrame(handling_logs)
    handling_log_path = config.REJECTED_RECORDS_DIR / "missing_value_handling_log.csv"
    log_df.to_csv(handling_log_path, index=False)

    # Save missing values report CSV and XLSX
    mv_report_csv = val_dq_dir / "missing_values_report.csv"
    mv_report_xlsx = val_dq_dir / "missing_values_report.xlsx"
    summary_df = pd.DataFrame(missing_summary)
    summary_df.to_csv(mv_report_csv, index=False)

    with pd.ExcelWriter(mv_report_xlsx, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Missing_Values_Summary", index=False)
        if not log_df.empty:
            log_df.to_excel(writer, sheet_name="Handling_Rules_Applied", index=False)

    # Save rejected records CSV for missing values
    rej_df = pd.DataFrame(rejected_missing, columns=[
        "dataset_name", "record_id", "field_name", "error_category", 
        "error_description", "validation_rule", "processing_stage", 
        "timestamp", "resolution_status", "suggested_correction"
    ])
    rej_path = rej_mv_dir / "missing_values_records.csv"
    rej_df.to_csv(rej_path, index=False)

    print("\n" + "=" * 80)
    print("MISSING VALUE PROCESSING SUMMARY:")
    print(f"Handling Log:       {handling_log_path} ({len(log_df)} rules documented)")
    print(f"Report CSV:         {mv_report_csv}")
    print(f"Report XLSX:        {mv_report_xlsx}")
    print(f"Quarantined Records: {rej_path} ({len(rej_df)} rejected)")
    print(f"Execution Time:     {time.time() - start_time:.2f} seconds")
    print("=" * 80)
    return handling_logs

if __name__ == "__main__":
    detect_and_handle_missing_values()
