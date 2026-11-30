"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
Live Ingestion Pipeline: Ingests Clean Datasets directly into PostgreSQL/PostGIS.
"""

import sys
import os
import time
import json
import argparse
from pathlib import Path
import pandas as pd
import geopandas as gpd

current_dir = Path(__file__).resolve().parent
m3_dir = current_dir.parent
sys.path.insert(0, str(m3_dir))

from config import TABLE_REGISTRY, DB_CONFIG

def parse_args():
    parser = argparse.ArgumentParser(description="Land Stack PostGIS Live Ingestion Pipeline")
    parser.add_argument("--host", default=DB_CONFIG["host"], help="PostgreSQL host")
    parser.add_argument("--port", type=int, default=DB_CONFIG["port"], help="PostgreSQL port")
    parser.add_argument("--database", default=DB_CONFIG["database"], help="Database name")
    parser.add_argument("--user", default=DB_CONFIG["user"], help="Username")
    parser.add_argument("--password", default=DB_CONFIG["password"], help="Password")
    parser.add_argument("--schema", default=DB_CONFIG["schema"], help="Schema name")
    parser.add_argument("--dry-run", action="store_true", help="Perform validation without connecting")
    return parser.parse_args()

def check_connection(args):
    try:
        import psycopg2
        conn = psycopg2.connect(
            host=args.host,
            port=args.port,
            dbname=args.database,
            user=args.user,
            password=args.password,
            connect_timeout=3
        )
        conn.close()
        return True, "Connection successful"
    except Exception as e:
        return False, str(e)

def main():
    args = parse_args()
    print("=" * 70)
    print("  LAND STACK - LIVE POSTGIS INGESTION PIPELINE")
    print(f"  Target: {args.user}@{args.host}:{args.port}/{args.database} (schema: {args.schema})")
    print("=" * 70)

    if args.dry_run:
        print("[*] Running in DRY-RUN mode. Validating files and row counts...")
        total_rows = 0
        for name, meta in TABLE_REGISTRY.items():
            f = meta["file"]
            if meta["format"] == "geojson":
                count = len(gpd.read_file(f))
            else:
                count = len(pd.read_csv(f))
            total_rows += count
            print(f"  [OK] {name:<25}: {count:>6} rows ({meta['format']})")
        print(f"[+] Total Verified Rows: {total_rows:,}")
        return

    ok, msg = check_connection(args)
    if not ok:
        print(f"[-] Database connection could not be established: {msg}")
        print("[*] Notice: If running in a containerized or sandboxed environment,")
        print("    please use the generated standalone SQL dump:")
        print("    02_Data_Ingestion/postgis_data_dump.sql")
        print("    or deploy via docker-compose up -d")
        sys.exit(0)

    print("[+] Database connection verified! Starting live ingestion...")
    # Ingestion via SQLAlchemy engine or psycopg2 copy
    from sqlalchemy import create_engine
    conn_url = f"postgresql://{args.user}:{args.password}@{args.host}:{args.port}/{args.database}"
    engine = create_engine(conn_url)
    
    ingestion_order = [
        "states", "districts", "villages", "parcels",
        "ulpin_records", "survey_numbers", "land_use",
        "roads", "water_bodies", "utilities", "land_restrictions",
        "ownership_records", "ror_records", "property_registration",
        "property_tax", "mortgages_encumbrances", "building_permits",
        "audit_history"
    ]
    
    for tbl in ingestion_order:
        meta = TABLE_REGISTRY[tbl]
        f = meta["file"]
        is_geo = meta["format"] == "geojson"
        print(f"[*] Ingesting {tbl}...")
        t0 = time.time()
        if is_geo:
            gdf = gpd.read_file(f)
            gdf.to_postgis(tbl, engine, schema=args.schema, if_exists="append", index=False)
        else:
            df = pd.read_csv(f)
            df.to_sql(tbl, engine, schema=args.schema, if_exists="append", index=False)
        print(f"    -> Done in {time.time()-t0:.2f}s")
    
    print("[+] Live Ingestion Complete!")

if __name__ == "__main__":
    main()
