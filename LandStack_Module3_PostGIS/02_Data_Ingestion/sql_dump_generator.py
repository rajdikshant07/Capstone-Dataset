"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
Standalone PostGIS SQL Dump Generator
Converts all 53,621 clean records from Module 2 into an enterprise SQL dump file.
"""

import sys
import time
import json
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely import wkt

# Ensure config is importable
current_dir = Path(__file__).resolve().parent
m3_dir = current_dir.parent
sys.path.insert(0, str(m3_dir))

from config import TABLE_REGISTRY, SCHEMA_DIR, INGESTION_DIR

DUMP_FILE = INGESTION_DIR / "postgis_data_dump.sql"
MANIFEST_FILE = INGESTION_DIR / "ingestion_manifest.json"

def sql_escape_str(val):
    if val is None or pd.isna(val):
        return "NULL"
    s = str(val).replace("'", "''")
    return f"'{s}'"

def sql_format_val(val, col_type):
    if val is None or pd.isna(val):
        return "NULL"
    if "int" in col_type.lower():
        try:
            return str(int(val))
        except:
            return "NULL"
    elif "float" in col_type.lower():
        try:
            return f"{float(val):.6f}".rstrip('0').rstrip('.') if '.' in f"{float(val):.6f}" else str(float(val))
        except:
            return "NULL"
    else:
        return sql_escape_str(val)

def generate_table_sql(name, meta, out_fp, batch_size=250):
    src_file = meta["file"]
    is_geo = meta["format"] == "geojson"
    print(f"[*] Processing table: {name} (source: {src_file.name})...")
    
    start_t = time.time()
    if is_geo:
        df = gpd.read_file(src_file)
    else:
        df = pd.read_csv(src_file)
    
    row_count = len(df)
    cols = [c for c in df.columns if c != "geometry"]
    
    out_fp.write(f"\n-- -----------------------------------------------------------------------------\n")
    out_fp.write(f"-- Table: {name} ({row_count} records)\n")
    out_fp.write(f"-- -----------------------------------------------------------------------------\n")
    
    # Columns list for SQL insert
    sql_cols = cols.copy()
    if is_geo:
        sql_cols.append("geometry")
    
    col_clause = ", ".join(sql_cols)
    
    for i in range(0, row_count, batch_size):
        chunk = df.iloc[i : i + batch_size]
        value_rows = []
        for _, row in chunk.iterrows():
            vals = []
            for c in cols:
                v = row[c]
                col_type = str(df[c].dtype)
                vals.append(sql_format_val(v, col_type))
            if is_geo:
                geom = row["geometry"]
                if geom is not None and not geom.is_empty:
                    geom_wkt = geom.wkt
                    # ST_GeomFromText with SRID 4326
                    vals.append(f"ST_GeomFromText('{geom_wkt}', 4326)")
                else:
                    vals.append("NULL")
            
            value_rows.append(f"    ({', '.join(vals)})")
        
        batch_sql = f"INSERT INTO {name} ({col_clause})\nVALUES\n" + ",\n".join(value_rows) + ";\n"
        out_fp.write(batch_sql)
    
    elapsed = time.time() - start_t
    print(f"    -> Ingested {row_count} rows in {elapsed:.2f}s")
    return {
        "table_name": name,
        "record_count": row_count,
        "is_geospatial": is_geo,
        "geometry_type": meta.get("geom_type"),
        "generation_time_seconds": round(elapsed, 2)
    }

def main():
    print("=" * 70)
    print("  LAND STACK - POSTGIS STANDALONE DATA DUMP GENERATOR")
    print("=" * 70)
    
    start_total = time.time()
    
    with open(DUMP_FILE, "w", encoding="utf-8") as f:
        f.write("-- =============================================================================\n")
        f.write("-- Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance\n")
        f.write("-- Standalone PostGIS 16 Data Dump (All 18 Clean Datasets / 53,621 Records)\n")
        f.write(f"-- Generated At: {pd.Timestamp.now().isoformat()}\n")
        f.write("-- Schema: landstack\n")
        f.write("-- Target Engine: PostgreSQL 16+ / PostGIS 3.4+\n")
        f.write("-- =============================================================================\n\n")
        f.write("SET search_path TO landstack, public;\n")
        f.write("SET client_encoding = 'UTF8';\n")
        f.write("SET standard_conforming_strings = on;\n")
        f.write("SET check_function_bodies = false;\n")
        f.write("SET client_min_messages = warning;\n\n")
        f.write("BEGIN;\n")
        
        table_reports = []
        # Ingestion topological order
        ingestion_order = [
            "states", "districts", "villages", "parcels",
            "ulpin_records", "survey_numbers", "land_use",
            "roads", "water_bodies", "utilities", "land_restrictions",
            "ownership_records", "ror_records", "property_registration",
            "property_tax", "mortgages_encumbrances", "building_permits",
            "audit_history"
        ]
        
        total_records = 0
        for tbl in ingestion_order:
            meta = TABLE_REGISTRY[tbl]
            info = generate_table_sql(tbl, meta, f)
            table_reports.append(info)
            total_records += info["record_count"]
            
        f.write("\n-- Refresh Materialized Views\n")
        f.write("REFRESH MATERIALIZED VIEW mv_district_land_use_summary;\n\n")
        f.write("COMMIT;\n")
        f.write("\n-- Vacuum and analyze after bulk loading\n")
        f.write("ANALYZE;\n")
    
    total_elapsed = time.time() - start_total
    
    # Save manifest
    manifest = {
        "database_name": "landstack_db",
        "schema": "landstack",
        "generated_timestamp": pd.Timestamp.now().isoformat(),
        "total_tables": len(table_reports),
        "total_records": total_records,
        "dump_file": str(DUMP_FILE.resolve()),
        "dump_file_size_bytes": DUMP_FILE.stat().st_size,
        "dump_file_size_mb": round(DUMP_FILE.stat().st_size / (1024 * 1024), 2),
        "execution_time_seconds": round(total_elapsed, 2),
        "tables": table_reports
    }
    
    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    
    print("=" * 70)
    print(f"[+] PostGIS Dump Generated: {DUMP_FILE.name} ({manifest['dump_file_size_mb']} MB)")
    print(f"[+] Total Records: {total_records:,} across {len(table_reports)} tables")
    print(f"[+] Total Duration: {total_elapsed:.2f}s")
    print(f"[+] Manifest Written: {MANIFEST_FILE.name}")
    print("=" * 70)

if __name__ == "__main__":
    main()
