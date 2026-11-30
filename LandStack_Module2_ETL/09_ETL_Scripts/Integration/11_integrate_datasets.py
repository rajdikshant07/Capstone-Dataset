"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Stage 11: Cross-Departmental Data Integration and Unified View Generation
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
import pandas as pd
import geopandas as gpd

# Add parent to path for config import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

def integrate_datasets():
    """Generates a cross-departmental integrated view linking spatial cadastre to all departmental records."""
    start_time = time.time()
    print("=" * 80)
    print("LAND STACK ETL - STAGE 11: CROSS-DEPARTMENTAL DATA INTEGRATION")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    integ_dir = config.SCRIPTS_DIR / "Integration"
    integ_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Master Parcels
    parcels_gdf = gpd.read_file(config.DATASET_PATHS["parcels"]["path"])
    print(f"Loaded Master Parcels: {len(parcels_gdf):,} records")

    # 2. Load Land Use
    lu_df = pd.read_csv(config.DATASET_PATHS["land_use"]["csv_path"])
    lu_subset = lu_df[["parcel_id", "land_use_category", "land_use_subcategory", "parcel_category", "confidence_score"]]

    # 3. Load Ownership (Get primary owner or aggregated co-owners)
    owner_df = pd.read_csv(config.DATASET_PATHS["ownership_records"]["path"])
    # Aggregate owners per parcel
    owner_agg = owner_df.groupby("parcel_id").agg(
        owner_count=("owner_id", "count"),
        primary_owner=("owner_name", "first"),
        ownership_type=("ownership_type", "first"),
        all_owners=("owner_name", lambda s: "; ".join(s))
    ).reset_index()

    # 4. Load RoR Records
    ror_df = pd.read_csv(config.DATASET_PATHS["ror_records"]["path"])
    ror_subset = ror_df[["parcel_id", "land_classification", "irrigation_status", "tenure_type", "state_ror_extract_type"]]

    # 5. Load Latest Property Tax
    tax_df = pd.read_csv(config.DATASET_PATHS["property_tax"]["path"])
    # Sort by financial year and get latest assessment
    latest_tax = tax_df.sort_values(by=["parcel_id", "financial_year"], ascending=[True, False]).groupby("parcel_id").first().reset_index()
    tax_subset = latest_tax[["parcel_id", "financial_year", "tax_amount_inr", "total_payable_inr", "payment_status"]].copy()
    tax_subset = tax_subset.rename(columns={
        "financial_year": "tax_financial_year",
        "tax_amount_inr": "latest_tax_inr",
        "payment_status": "tax_payment_status"
    })

    # 6. Load Mortgages (Filter active)
    mort_df = pd.read_csv(config.DATASET_PATHS["mortgages_encumbrances"]["path"])
    active_mort = mort_df[mort_df["encumbrance_status"] == "Active"].groupby("parcel_id").first().reset_index()
    mort_subset = active_mort[["parcel_id", "lender_name", "loan_amount_inr", "encumbrance_status"]].copy()
    mort_subset = mort_subset.rename(columns={
        "lender_name": "mortgage_lender",
        "loan_amount_inr": "active_mortgage_inr",
        "encumbrance_status": "mortgage_status"
    })

    # 7. Load Land Restrictions (Active)
    restr_df = pd.read_csv(config.DATASET_PATHS["land_restrictions"]["csv_path"])
    active_restr = restr_df[restr_df["status"] == "Active"].groupby("parcel_id").first().reset_index()
    restr_subset = active_restr[["parcel_id", "restriction_type", "issuing_authority"]].copy()
    restr_subset = restr_subset.rename(columns={
        "restriction_type": "active_restriction_type",
        "issuing_authority": "restriction_authority"
    })

    # 8. Load Building Permits (Latest)
    perm_df = pd.read_csv(config.DATASET_PATHS["building_permits"]["path"])
    latest_perm = perm_df.sort_values(by=["parcel_id", "application_date"], ascending=[True, False]).groupby("parcel_id").first().reset_index()
    perm_subset = latest_perm[["parcel_id", "permit_type", "approval_status"]].copy()
    perm_subset = perm_subset.rename(columns={
        "permit_type": "building_permit_type",
        "approval_status": "permit_approval_status"
    })

    # Perform Sequential Left Joins on master parcel cadastre
    print("Joining cross-departmental datasets using parcel_id ...")
    integrated_df = parcels_gdf[[
        "parcel_id", "simulated_ulpin", "state_name", "district_name", "village_name",
        "survey_number", "sub_survey_number", "area_sq_m", "area_hectares", "centroid_latitude", "centroid_longitude"
    ]].copy()

    integrated_df = integrated_df.merge(lu_subset, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(owner_agg, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(ror_subset, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(tax_subset, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(mort_subset, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(restr_subset, on="parcel_id", how="left")
    integrated_df = integrated_df.merge(perm_subset, on="parcel_id", how="left")

    # Fill NA values for parcels without specific encumbrances
    integrated_df["mortgage_status"] = integrated_df["mortgage_status"].fillna("Unencumbered")
    integrated_df["active_mortgage_inr"] = integrated_df["active_mortgage_inr"].fillna(0.0)
    integrated_df["active_restriction_type"] = integrated_df["active_restriction_type"].fillna("None (Clear Title)")
    integrated_df["building_permit_type"] = integrated_df["building_permit_type"].fillna("No Permit Applied")
    integrated_df["permit_approval_status"] = integrated_df["permit_approval_status"].fillna("N/A")

    # Save Demonstration Integrated Sample CSV (and full dataset)
    integrated_csv_path = integ_dir / "integrated_parcel_sample.csv"
    integrated_df.to_csv(integrated_csv_path, index=False)

    integration_stats = {
        "stage": "11_integrate_datasets",
        "execution_timestamp": datetime.now().isoformat(),
        "elapsed_seconds": round(time.time() - start_time, 2),
        "total_master_parcels": len(parcels_gdf),
        "integrated_records": len(integrated_df),
        "integrated_columns": len(integrated_df.columns),
        "column_names": list(integrated_df.columns),
        "departmental_linkages": {
            "land_use_linked": int(integrated_df["land_use_category"].notnull().sum()),
            "ownership_linked": int(integrated_df["primary_owner"].notnull().sum()),
            "ror_linked": int(integrated_df["state_ror_extract_type"].notnull().sum()),
            "tax_linked": int(integrated_df["tax_payment_status"].notnull().sum()),
            "active_mortgages_linked": int((integrated_df["mortgage_status"] == "Active").sum()),
            "active_restrictions_linked": int((integrated_df["active_restriction_type"] != "None (Clear Title)").sum()),
            "permits_linked": int((integrated_df["building_permit_type"] != "No Permit Applied").sum())
        },
        "integration_status": "SUCCESSFUL"
    }

    integ_json_path = integ_dir / "integration_report.json"
    with open(integ_json_path, "w", encoding="utf-8") as f:
        json.dump(integration_stats, f, indent=2)

    print("\n" + "=" * 80)
    print("DATA INTEGRATION COMPLETE:")
    print(f"Integrated Parcels View: {integrated_csv_path} ({len(integrated_df):,} rows x {len(integrated_df.columns)} cols)")
    print(f"Integration Report JSON: {integ_json_path}")
    print(f"Execution Time:          {time.time() - start_time:.2f} seconds")
    print("=" * 80)
    return integration_stats

if __name__ == "__main__":
    integrate_datasets()
