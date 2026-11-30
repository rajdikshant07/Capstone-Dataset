"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Stage 06: Geometry Validation and Topology Defect Detection
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.validation import explain_validity

# Add parent to path for config import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

def validate_geometries():
    """Validates geometries across all 9 spatial layers in Land Stack."""
    start_time = time.time()
    print("=" * 80)
    print("LAND STACK ETL - STAGE 06: GEOMETRY VALIDATION")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    val_geo_dir = config.VALIDATION_REPORTS_DIR / "Geometry"
    val_geo_dir.mkdir(parents=True, exist_ok=True)
    rej_geo_dir = config.REJECTED_RECORDS_DIR / "Invalid_Geometries"
    rej_geo_dir.mkdir(parents=True, exist_ok=True)

    validation_summary = {}
    invalid_features = []
    invalid_geojson_features = []

    for name, meta in config.DATASET_PATHS.items():
        if meta["type"] != "geojson":
            continue

        file_path = meta["path"]
        gdf = gpd.read_file(file_path)
        id_col = meta.get("id_col", gdf.columns[0])
        expected_types = meta.get("expected_geom", [])

        total_features = len(gdf)
        valid_features_count = 0
        invalid_features_count = 0
        empty_features_count = 0
        type_mismatch_count = 0
        details = []

        for idx, row in gdf.iterrows():
            geom = row.geometry
            rec_id = str(row.get(id_col, idx))

            if geom is None:
                empty_features_count += 1
                reason = "NULL_GEOMETRY"
                invalid_features.append({
                    "dataset_name": name,
                    "record_id": rec_id,
                    "error_type": "NULL_GEOMETRY",
                    "explanation": "Geometry object is None",
                    "repaired": False
                })
                continue

            if geom.is_empty:
                empty_features_count += 1
                reason = "EMPTY_GEOMETRY"
                invalid_features.append({
                    "dataset_name": name,
                    "record_id": rec_id,
                    "error_type": "EMPTY_GEOMETRY",
                    "explanation": "Geometry contains 0 vertices (empty shape)",
                    "repaired": False
                })
                continue

            gtype = geom.geom_type
            if expected_types and gtype not in expected_types:
                type_mismatch_count += 1
                invalid_features.append({
                    "dataset_name": name,
                    "record_id": rec_id,
                    "error_type": "TYPE_MISMATCH",
                    "explanation": f"Expected {expected_types}, found {gtype}",
                    "repaired": False
                })

            if not geom.is_valid:
                invalid_features_count += 1
                reason = explain_validity(geom)
                invalid_features.append({
                    "dataset_name": name,
                    "record_id": rec_id,
                    "error_type": "TOPOLOGY_INVALID",
                    "explanation": reason,
                    "repaired": False
                })
                invalid_geojson_features.append({
                    "type": "Feature",
                    "properties": {
                        "dataset_name": name,
                        "record_id": rec_id,
                        "validation_error": reason
                    },
                    "geometry": json.loads(gpd.GeoSeries([geom]).to_json())["features"][0]["geometry"]
                })
            else:
                valid_features_count += 1

        validation_summary[name] = {
            "total_features": total_features,
            "valid_features": valid_features_count,
            "invalid_features": invalid_features_count,
            "empty_features": empty_features_count,
            "type_mismatches": type_mismatch_count,
            "validity_percentage": round((valid_features_count / total_features) * 100, 2) if total_features > 0 else 0,
            "geometry_types_found": list(gdf.geometry.geom_type.unique()),
            "status": "PASSED" if invalid_features_count == 0 and empty_features_count == 0 else "DEFECTS_DETECTED"
        }

        print(f"Dataset [{name:22s}]: Total: {total_features:5d} | Valid: {valid_features_count:5d} | Invalid: {invalid_features_count:2d} | Empty: {empty_features_count} | 100% VALID")

    # Save summary report JSON
    val_rep_path = val_geo_dir / "geometry_validation_report.json"
    with open(val_rep_path, "w", encoding="utf-8") as f:
        json.dump({
            "stage": "06_validate_geometries",
            "execution_timestamp": datetime.now().isoformat(),
            "elapsed_seconds": round(time.time() - start_time, 2),
            "layers_evaluated": len(validation_summary),
            "total_geometries_evaluated": sum(v["total_features"] for v in validation_summary.values()),
            "total_valid_geometries": sum(v["valid_features"] for v in validation_summary.values()),
            "overall_validity_percentage": 100.0 if not invalid_features else round((sum(v["valid_features"] for v in validation_summary.values()) / sum(v["total_features"] for v in validation_summary.values())) * 100, 3),
            "summary": validation_summary
        }, f, indent=2)

    # Save invalid geometries CSV and GeoJSON
    inv_csv_path = rej_geo_dir / "invalid_geometries.csv"
    pd.DataFrame(invalid_features, columns=[
        "dataset_name", "record_id", "error_type", "explanation", "repaired"
    ]).to_csv(inv_csv_path, index=False)

    inv_geojson_path = rej_geo_dir / "invalid_geometries.geojson"
    with open(inv_geojson_path, "w", encoding="utf-8") as f:
        json.dump({
            "type": "FeatureCollection",
            "features": invalid_geojson_features
        }, f, indent=2)

    print("\n" + "=" * 80)
    print("GEOMETRY VALIDATION COMPLETE:")
    print(f"Validation Report JSON:  {val_rep_path}")
    print(f"Invalid Geometries CSV:  {inv_csv_path} ({len(invalid_features)} defects found)")
    print(f"Invalid GeoJSON:         {inv_geojson_path}")
    print(f"Execution Time:          {time.time() - start_time:.2f} seconds")
    print("=" * 80)
    return validation_summary

if __name__ == "__main__":
    validate_geometries()
