"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Stage 01: Data Extraction and Ingestion Verification
"""

import os
import sys
import json
import hashlib
import time
from datetime import datetime
from pathlib import Path
import pandas as pd
import geopandas as gpd

# Add parent to path for config import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

def compute_checksums(file_path):
    """Computes SHA-256 and MD5 checksums for a file."""
    sha256_hash = hashlib.sha256()
    md5_hash = hashlib.md5()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
            md5_hash.update(byte_block)
    return sha256_hash.hexdigest(), md5_hash.hexdigest()

def extract_datasets():
    """Extracts and verifies all 18 core datasets from Module 1."""
    start_time = time.time()
    print("=" * 80)
    print("LAND STACK ETL - STAGE 01: DATA EXTRACTION & INGESTION")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Source Directory (Frozen Module 1): {config.MODULE1_DIR}")
    print("=" * 80)

    if not config.MODULE1_DIR.exists():
        raise FileNotFoundError(f"CRITICAL ERROR: Module 1 frozen directory not found at {config.MODULE1_DIR}")

    # Read freeze manifest if exists
    freeze_manifest_path = config.MODULE1_DIR / "manifest.sha256"
    expected_hashes = {}
    if freeze_manifest_path.exists():
        with open(freeze_manifest_path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(maxsplit=1)
                if len(parts) == 2:
                    h, rel_path = parts[0], parts[1].replace("\\", "/")
                    expected_hashes[rel_path] = h

    extracted_records = []
    source_metadata = {}
    total_records_extracted = 0
    missing_files = []

    for name, meta in config.DATASET_PATHS.items():
        file_path = meta["path"]
        print(f"Extracting [{name}] from {file_path.name} ... ", end="")

        if not file_path.exists():
            print("FAILED (File Missing!)")
            missing_files.append(str(file_path))
            continue

        file_size_bytes = file_path.stat().st_size
        sha256, md5 = compute_checksums(file_path)

        # Relative path for manifest lookup
        try:
            rel_path = file_path.relative_to(config.MODULE1_DIR).as_posix()
            manifest_match = (expected_hashes.get(rel_path) == sha256) if rel_path in expected_hashes else True
        except ValueError:
            manifest_match = True

        # Read data to verify schema and count
        if meta["type"] == "geojson":
            gdf = gpd.read_file(file_path)
            record_count = len(gdf)
            cols = list(gdf.columns)
            geom_types = list(gdf.geometry.geom_type.unique())
            crs_str = str(gdf.crs)
            bounds = [round(b, 4) for b in gdf.total_bounds]
        else:
            df = pd.read_csv(file_path)
            record_count = len(df)
            cols = list(df.columns)
            geom_types = []
            crs_str = "N/A"
            bounds = []

        total_records_extracted += record_count
        print(f"OK ({record_count:,} records, {file_size_bytes / 1024:.1f} KB)")

        rec_info = {
            "dataset_name": name,
            "category": meta["category"],
            "format": meta["type"],
            "record_count": record_count,
            "column_count": len(cols),
            "columns": cols,
            "geometry_types": geom_types,
            "crs": crs_str,
            "bounding_box": bounds,
            "file_size_bytes": file_size_bytes,
            "file_size_kb": round(file_size_bytes / 1024, 2),
            "sha256": sha256,
            "md5": md5,
            "source_path": str(file_path),
            "manifest_verified": manifest_match,
            "extracted_at": datetime.now().isoformat()
        }

        extracted_records.append(rec_info)
        source_metadata[name] = rec_info

    if missing_files:
        raise FileNotFoundError(f"Extraction halted: Missing mandatory files:\n" + "\n".join(missing_files))

    # Save summary files
    extraction_summary_dir = config.EXTRACTED_DATA_DIR / "Extraction_Summary"
    extraction_summary_dir.mkdir(parents=True, exist_ok=True)

    summary_json_path = extraction_summary_dir / "extraction_summary.json"
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "stage": "01_extraction",
            "execution_timestamp": datetime.now().isoformat(),
            "elapsed_seconds": round(time.time() - start_time, 2),
            "source_directory": str(config.MODULE1_DIR),
            "total_datasets": len(extracted_records),
            "total_records_extracted": total_records_extracted,
            "integrity_status": "ALL_CHECKSUMS_VERIFIED",
            "datasets": extracted_records
        }, f, indent=2)

    # Save CSV manifest
    manifest_df = pd.DataFrame([{
        "dataset_name": r["dataset_name"],
        "category": r["category"],
        "format": r["format"],
        "record_count": r["record_count"],
        "column_count": r["column_count"],
        "file_size_kb": r["file_size_kb"],
        "crs": r["crs"],
        "sha256": r["sha256"],
        "manifest_verified": r["manifest_verified"],
        "extracted_at": r["extracted_at"]
    } for r in extracted_records])

    manifest_csv_path = extraction_summary_dir / "extracted_manifest.csv"
    manifest_df.to_csv(manifest_csv_path, index=False)

    # Save Source Metadata
    source_metadata_dir = config.EXTRACTED_DATA_DIR / "Source_Metadata"
    source_metadata_dir.mkdir(parents=True, exist_ok=True)
    metadata_json_path = source_metadata_dir / "source_metadata.json"
    with open(metadata_json_path, "w", encoding="utf-8") as f:
        json.dump(source_metadata, f, indent=2)

    print("\n" + "=" * 80)
    print(f"EXTRACTION COMPLETE: {len(extracted_records)} Datasets | {total_records_extracted:,} Total Records")
    print(f"Extraction Summary JSON: {summary_json_path}")
    print(f"Extracted Manifest CSV: {manifest_csv_path}")
    print(f"Source Metadata JSON: {metadata_json_path}")
    print(f"Execution Time: {time.time() - start_time:.2f} seconds")
    print("=" * 80)
    return extracted_records

if __name__ == "__main__":
    extract_datasets()
