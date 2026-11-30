"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
Automated Data Dictionary Generator
Produces database_data_dictionary.csv for all 18 tables.
"""

import sys
import json
from pathlib import Path
import pandas as pd

current_dir = Path(__file__).resolve().parent
m3_dir = current_dir.parent
sys.path.insert(0, str(m3_dir))

from config import TABLE_REGISTRY, ERD_DIR

INSPECTION_FILE = m3_dir / "schema_inspection.json"
OUTPUT_CSV = ERD_DIR / "database_data_dictionary.csv"

def get_field_description(table, col):
    descriptions = {
        "state_id": "Primary 2-letter state identifier (e.g. MH, PB, GJ)",
        "state_code": "Official Census/LGD 2-digit state code (e.g. 27 for Maharashtra)",
        "state_name": "Full official state name",
        "district_id": "Unique district identifier formatted as STATE_DIST",
        "district_code": "Official 2-digit district code",
        "district_name": "Full district name",
        "village_id": "Standardized village revenue identifier (VIL_STATE_DIST_NNN)",
        "village_code": "Local Government Directory (LGD) village revenue code",
        "village_name": "Revenue village name",
        "parcel_id": "Unique master cadastral parcel identifier (PRC_STATE_DIST_VIL_NNNN)",
        "simulated_ulpin": "Unique 14-character alphanumeric Simulated ULPIN",
        "ulpin": "Unique 14-character alphanumeric Simulated ULPIN",
        "survey_number": "Cadastral survey number assigned by Revenue/Survey Dept",
        "sub_survey_number": "Subdivided survey plot number or hissa number",
        "area_sq_m": "Total surface area of the land parcel in square meters",
        "area_hectares": "Total parcel area expressed in standard metric hectares (1 Ha = 10,000 sq.m)",
        "perimeter_m": "Total boundary perimeter length in meters",
        "centroid_latitude": "Latitude coordinate of parcel geometric center (WGS 84)",
        "centroid_longitude": "Longitude coordinate of parcel geometric center (WGS 84)",
        "land_use_category": "Broad land classification (Agricultural, Residential, Commercial, Industrial, Forest)",
        "land_use_subcategory": "Detailed classification (e.g. Irrigated Double Crop, IT Park, Residential Plotted)",
        "geometry": "PostGIS 2D spatial geometry column (EPSG:4326 WGS 84)",
        "owner_name": "Name of legal property owner or title holder",
        "ownership_type": "Type of ownership (Sole Ownership, Joint Tenancy, Corporate, Government)",
        "ownership_percentage": "Percentage share of total parcel owned (1.00 - 100.00%)",
        "tenure_type": "Land tenure class (Occupant Class I, Class II, Government Lessee)",
        "irrigation_status": "Irrigation availability (Canal Irrigated, Well/Tube Well, Rainfed)",
        "deed_number": "Sub-Registrar registered document / deed serial number",
        "transaction_value_inr": "Total declared financial transaction value in Indian Rupees",
        "financial_year": "Assessment financial year (e.g. 2024-2025)",
        "total_payable_inr": "Total computed property tax demand including cess and penalties",
        "payment_status": "Tax or loan payment status (paid, pending, overdue, encumbered, cleared)",
        "lender_name": "Name of commercial bank, NBFC, or financial institution holding charge",
        "loan_amount_inr": "Total sanctioned mortgage / lien amount secured against the parcel",
        "encumbrance_status": "Mortgage status flag (encumbered or cleared)",
        "application_number": "Municipal town planning building permit application number",
        "approval_status": "Planning clearance status (approved, rejected, in_review, submitted)",
        "operation_type": "Database DML audit operation type (INSERT, UPDATE, DELETE, MUTATION)",
        "data_status": "Data governance authenticity badge (SYNTHETIC_SIMULATION)",
        "provenance": "Complete lineage, algorithm origin, and processing history"
    }
    return descriptions.get(col, f"Cadastral attribute {col} for table {table}")

def main():
    with open(INSPECTION_FILE, "r", encoding="utf-8") as f:
        schema = json.load(f)
        
    records = []
    for tbl_name, tbl_info in schema.items():
        meta = TABLE_REGISTRY[tbl_name]
        pk_col = meta.get("pk")
        fk_dict = meta.get("fk", {})
        
        for col_name, col_meta in tbl_info["columns"].items():
            is_pk = (col_name == pk_col)
            is_fk = (col_name in fk_dict)
            ref_tbl = fk_dict.get(col_name, "")
            
            # Map Python dtype to PostgreSQL / PostGIS type
            py_dtype = col_meta["dtype"]
            if col_name == "geometry":
                geom_type = meta.get("geom_type", "Geometry")
                sql_type = f"geometry({geom_type}, 4326)"
            elif "int" in py_dtype.lower():
                sql_type = "INTEGER"
            elif "float" in py_dtype.lower():
                sql_type = "NUMERIC(14,4)"
            elif "date" in col_name.lower():
                sql_type = "DATE"
            elif "time" in col_name.lower():
                sql_type = "TIMESTAMPTZ"
            elif col_name in ["old_value", "new_value", "description", "disclaimer", "state_specific_metadata"]:
                sql_type = "TEXT"
            else:
                sql_type = "VARCHAR"
                
            nullable = (col_meta["nulls"] > 0)
            
            records.append({
                "table_name": tbl_name,
                "column_name": col_name,
                "sql_data_type": sql_type,
                "is_primary_key": "YES" if is_pk else "NO",
                "is_foreign_key": "YES" if is_fk else "NO",
                "referenced_table": ref_tbl,
                "is_nullable": "YES" if nullable else "NO",
                "null_count": col_meta["nulls"],
                "sample_value": str(col_meta["sample"])[:60],
                "description": get_field_description(tbl_name, col_name)
            })
            
    df = pd.DataFrame(records)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"[+] Data dictionary generated: {OUTPUT_CSV.name} ({len(df)} columns across {len(schema)} tables)")

if __name__ == "__main__":
    main()
