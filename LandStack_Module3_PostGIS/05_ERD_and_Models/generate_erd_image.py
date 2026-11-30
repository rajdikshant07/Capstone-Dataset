"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
Visual Schema Architecture & ERD Diagram Generator
Generates erd_schema_architecture.png for reports and presentations.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

out_dir = Path(__file__).resolve().parent
out_png = out_dir / "erd_schema_architecture.png"

def create_erd_image():
    fig, ax = plt.subplots(figsize=(16, 11), dpi=200)
    ax.set_facecolor("#0f172a")
    fig.patch.set_facecolor("#0f172a")
    
    # Title & Subtitle
    plt.text(0.5, 0.96, "LAND STACK: ENTERPRISE GEOSPATIAL DATABASE ARCHITECTURE",
             ha="center", va="center", color="#38bdf8", fontsize=18, fontweight="bold")
    plt.text(0.5, 0.93, "PostgreSQL 16.2 + PostGIS 3.4.2 Spatial Engine | 18 Tables | 53,621 Records",
             ha="center", va="center", color="#94a3b8", fontsize=11)
    
    # Define Layers
    layers = [
        {
            "name": "LAYER 1: ADMINISTRATIVE HIERARCHY",
            "color": "#1e3a8a",
            "border": "#3b82f6",
            "box": (0.05, 0.72, 0.90, 0.17),
            "tables": [
                ("states", "3 rows | Polygon 4326\nPK: state_id\nUK: state_code", 0.08, 0.74, 0.25, 0.12),
                ("districts", "15 rows | Polygon 4326\nPK: district_id\nFK: state_id", 0.38, 0.74, 0.25, 0.12),
                ("villages", "75 rows | Polygon 4326\nPK: village_id\nFK: district_id, state_id", 0.68, 0.74, 0.24, 0.12)
            ]
        },
        {
            "name": "LAYER 2: MASTER CADASTRE & GEODETIC IDENTIFICATION",
            "color": "#064e3b",
            "border": "#10b981",
            "box": (0.05, 0.50, 0.90, 0.19),
            "tables": [
                ("parcels", "5,250 rows | Polygon 4326\nPK: parcel_id\nUK: simulated_ulpin\nFK: village_id, district_id", 0.08, 0.52, 0.27, 0.14),
                ("ulpin_records", "5,250 rows | 1:1 Identity\nPK: ulpin\nFK: parcel_id\nSpatial Centroid", 0.38, 0.52, 0.26, 0.14),
                ("survey_numbers", "5,250 rows | 1:1 Mapping\nPK: survey_id\nFK: parcel_id\nFull Survey Ref", 0.67, 0.52, 0.25, 0.14)
            ]
        },
        {
            "name": "LAYER 3: SPATIAL INFRASTRUCTURE & RESTRICTIONS",
            "color": "#581c87",
            "border": "#a855f7",
            "box": (0.05, 0.29, 0.90, 0.18),
            "tables": [
                ("land_use", "5,250 rows | Polygon\nPK: land_use_id\nFK: parcel_id", 0.07, 0.31, 0.16, 0.13),
                ("roads", "375 rows | LineString\nPK: road_id\nFK: village_id", 0.25, 0.31, 0.16, 0.13),
                ("water_bodies", "105 rows | Geometry\nPK: waterbody_id\nFK: village_id", 0.43, 0.31, 0.16, 0.13),
                ("utilities", "900 rows | Geometry\nPK: utility_id\nFK: parcel_id", 0.61, 0.31, 0.16, 0.13),
                ("land_restrictions", "450 rows | Polygon\nPK: restriction_id\nFK: parcel_id", 0.79, 0.31, 0.15, 0.13)
            ]
        },
        {
            "name": "LAYER 4: DEPARTMENTAL ENTERPRISE REGISTRIES",
            "color": "#7c2d12",
            "border": "#f97316",
            "box": (0.05, 0.04, 0.90, 0.22),
            "tables": [
                ("ownership_records", "6,748 rows\nPK: owner_id\nFK: parcel_id", 0.07, 0.06, 0.115, 0.16),
                ("ror_records", "5,250 rows\nPK: ror_id\nFK: parcel_id", 0.20, 0.06, 0.115, 0.16),
                ("property_registration", "2,500 rows\nPK: registration_id\nFK: parcel_id", 0.33, 0.06, 0.115, 0.16),
                ("property_tax", "10,500 rows\nPK: tax_id\nFK: parcel_id", 0.46, 0.06, 0.115, 0.16),
                ("mortgages_encumbrances", "1,250 rows\nPK: encumbrance_id\nFK: parcel_id", 0.59, 0.06, 0.115, 0.16),
                ("building_permits", "950 rows\nPK: permit_id\nFK: parcel_id", 0.72, 0.06, 0.115, 0.16),
                ("audit_history", "3,500 rows\nPK: audit_id\nFK: parcel_id", 0.85, 0.06, 0.09, 0.16)
            ]
        }
    ]
    
    for layer in layers:
        bx, by, bw, bh = layer["box"]
        # Outer layer container
        rect = patches.FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.01",
                                      linewidth=1.5, edgecolor=layer["border"], facecolor=layer["color"], alpha=0.35)
        ax.add_patch(rect)
        # Layer title
        plt.text(bx + 0.02, by + bh - 0.03, layer["name"], color=layer["border"],
                 fontsize=10, fontweight="bold", va="top")
        
        # Inner tables
        for tbl in layer["tables"]:
            t_name, t_desc, tx, ty, tw, th = tbl
            t_rect = patches.FancyBboxPatch((tx, ty), tw, th, boxstyle="round,pad=0.008",
                                            linewidth=1.2, edgecolor="#64748b", facecolor="#1e293b")
            ax.add_patch(t_rect)
            # Table Header
            plt.text(tx + tw/2, ty + th - 0.025, t_name, color="#f8fafc",
                     fontsize=9, fontweight="bold", ha="center", va="top")
            # Table Body
            plt.text(tx + tw/2, ty + th/2 - 0.015, t_desc, color="#cbd5e1",
                     fontsize=7, ha="center", va="center")
            
    # Connecting Relationship Arrows
    # 1. State -> District
    ax.annotate("", xy=(0.38, 0.80), xytext=(0.33, 0.80),
                arrowprops=dict(arrowstyle="->", color="#60a5fa", lw=1.5))
    # 2. District -> Village
    ax.annotate("", xy=(0.68, 0.80), xytext=(0.63, 0.80),
                arrowprops=dict(arrowstyle="->", color="#60a5fa", lw=1.5))
    # 3. Village -> Parcels
    ax.annotate("", xy=(0.21, 0.66), xytext=(0.80, 0.74),
                arrowprops=dict(arrowstyle="->", color="#34d399", lw=1.5, connectionstyle="arc3,rad=-0.25"))
    # 4. Parcels -> ULPIN
    ax.annotate("", xy=(0.38, 0.59), xytext=(0.35, 0.59),
                arrowprops=dict(arrowstyle="<->", color="#34d399", lw=1.5))
    # 5. Parcels -> Survey
    ax.annotate("", xy=(0.67, 0.59), xytext=(0.64, 0.59),
                arrowprops=dict(arrowstyle="<->", color="#34d399", lw=1.5))
    # 6. Parcels -> Registries
    ax.annotate("", xy=(0.45, 0.22), xytext=(0.21, 0.52),
                arrowprops=dict(arrowstyle="->", color="#fb923c", lw=1.5, connectionstyle="arc3,rad=-0.2"))
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    
    plt.tight_layout()
    plt.savefig(out_png, dpi=200, bbox_inches="tight", facecolor="#0f172a")
    plt.close()
    print(f"[+] ERD Schema Architecture image generated: {out_png.name}")

if __name__ == "__main__":
    create_erd_image()
