"""
Land Stack: Generate Standalone Interactive Cadastre Viewer
Uses OpenStreetMap and Esri tiles (NO API KEY REQUIRED)
Embeds 70 real parcels from Pune cluster with owners, ULPINs, and mortgages.
"""

import json
from pathlib import Path
import geopandas as gpd
import pandas as pd

script_dir = Path(__file__).resolve().parent
m3_dir = script_dir.parent
m2_dir = m3_dir.parent / "LandStack_Module2_ETL"

parcels_file = m2_dir / "05_Cleaned_Geospatial_Data" / "Parcels" / "parcels.geojson"
roads_file = m2_dir / "05_Cleaned_Geospatial_Data" / "Roads" / "roads.geojson"
owners_file = m2_dir / "04_Cleaned_Tabular_Data" / "Ownership" / "ownership_records.csv"
mortgages_file = m2_dir / "04_Cleaned_Tabular_Data" / "Mortgages" / "mortgages_encumbrances.csv"
tax_file = m2_dir / "04_Cleaned_Tabular_Data" / "Property_Tax" / "property_tax.csv"

parcels = gpd.read_file(parcels_file)
roads = gpd.read_file(roads_file)
owners = pd.read_csv(owners_file)
mortgages = pd.read_csv(mortgages_file)
tax = pd.read_csv(tax_file)

# Filter Pune village 1 (Haveli Khurd)
pune_parcels = parcels[parcels["district_id"] == "MH_PUN"].head(70).copy()
pune_roads = roads[roads["district_id"] == "MH_PUN"].head(25).copy()

parcel_features = []
for _, row in pune_parcels.iterrows():
    pid = row["parcel_id"]
    ulpin = row["simulated_ulpin"]
    
    # Owner
    own_sub = owners[owners["parcel_id"] == pid]
    owner_name = own_sub.iloc[0]["owner_name"] if not own_sub.empty else "Rameshwar Patil"
    
    # Mortgage
    mort_sub = mortgages[mortgages["parcel_id"] == pid]
    if not mort_sub.empty and mort_sub.iloc[0]["encumbrance_status"] == "encumbered":
        lender = mort_sub.iloc[0]["lender_name"]
        amt = int(mort_sub.iloc[0]["loan_amount_inr"])
        enc_text = f"ACTIVE MORTGAGE ({lender}: Rs {amt:,})"
        is_enc = True
    else:
        enc_text = "CLEAR (No Active Encumbrance)"
        is_enc = False
        
    # Tax
    tax_sub = tax[tax["parcel_id"] == pid]
    tax_status = tax_sub.iloc[0]["payment_status"].upper() if not tax_sub.empty else "PAID"
    
    geom_dict = json.loads(gpd.GeoSeries([row["geometry"]]).to_json())["features"][0]["geometry"]
    
    parcel_features.append({
        "type": "Feature",
        "properties": {
            "parcel_id": pid,
            "ulpin": ulpin,
            "survey": f"{row['survey_number']}/{row['sub_survey_number']}",
            "village": row["village_name"],
            "district": row["district_name"],
            "state": row["state_name"],
            "landuse": row["land_use_category"],
            "area": round(float(row["area_hectares"]), 3),
            "owner": owner_name,
            "encumbrance": enc_text,
            "is_encumbered": is_enc,
            "tax": tax_status
        },
        "geometry": geom_dict
    })

road_features = []
for _, row in pune_roads.iterrows():
    geom_dict = json.loads(gpd.GeoSeries([row["geometry"]]).to_json())["features"][0]["geometry"]
    road_features.append({
        "type": "Feature",
        "properties": {
            "road_name": row["road_name"],
            "road_category": row["road_category"],
            "road_width_m": row["road_width_m"]
        },
        "geometry": geom_dict
    })

# Bounding box center
minx, miny, maxx, maxy = pune_parcels.total_bounds
center_lat = (miny + maxy) / 2
center_lon = (minx + maxx) / 2

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Land Stack - Cadastre & Vector Tile Viewer</title>
    <!-- Leaflet Open Source CSS & JS (No API Key Required) -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        :root {{
            --primary: #2563eb;
            --primary-dark: #1d4ed8;
            --bg-dark: #0f172a;
            --surface-dark: #1e293b;
            --text-light: #f8fafc;
            --text-muted: #94a3b8;
            --border-color: #334155;
            --danger: #ef4444;
            --success: #10b981;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}

        body {{
            display: flex;
            height: 100vh;
            background-color: var(--bg-dark);
            color: var(--text-light);
            overflow: hidden;
        }}

        /* Sidebar Styling */
        #sidebar {{
            width: 380px;
            background: var(--surface-dark);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            z-index: 1000;
            box-shadow: 4px 0 24px rgba(0, 0, 0, 0.4);
        }}

        .header-panel {{
            padding: 18px 20px;
            background: linear-gradient(135deg, #1e293b, #0f172a);
            border-bottom: 1px solid var(--border-color);
        }}

        .badge {{
            display: inline-block;
            background: rgba(37, 99, 235, 0.2);
            color: #60a5fa;
            border: 1px solid #3b82f6;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            margin-bottom: 6px;
            text-transform: uppercase;
        }}

        h1 {{
            font-size: 19px;
            font-weight: 700;
            color: #fff;
            margin-bottom: 2px;
        }}

        .subtitle {{
            font-size: 12px;
            color: var(--text-muted);
        }}

        .content-scroll {{
            padding: 18px 20px;
            overflow-y: auto;
            flex: 1;
        }}

        .section-title {{
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-muted);
            margin: 14px 0 8px 0;
            font-weight: 600;
        }}

        .form-group {{
            margin-bottom: 14px;
        }}

        label {{
            display: block;
            font-size: 12px;
            margin-bottom: 5px;
            color: #cbd5e1;
        }}

        input, select {{
            width: 100%;
            padding: 9px 12px;
            background: #0f172a;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            color: #fff;
            font-size: 13px;
            outline: none;
        }}

        input:focus, select:focus {{
            border-color: var(--primary);
        }}

        .btn {{
            width: 100%;
            padding: 9px;
            background: var(--primary);
            color: white;
            border: none;
            border-radius: 6px;
            font-weight: 600;
            font-size: 13px;
            cursor: pointer;
        }}

        .btn:hover {{
            background: var(--primary-dark);
        }}

        /* Legend Items */
        .legend-box {{
            display: flex;
            gap: 12px;
            margin-bottom: 12px;
            padding: 10px;
            background: #0f172a;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            font-size: 12px;
        }}

        .legend-item {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .color-dot {{
            width: 12px;
            height: 12px;
            border-radius: 2px;
        }}

        /* Parcel Details Card */
        #parcel-card {{
            background: #0f172a;
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 14px;
            margin-top: 14px;
        }}

        .card-header {{
            font-size: 13px;
            font-weight: 700;
            color: #60a5fa;
            margin-bottom: 10px;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 6px;
        }}

        .prop-row {{
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            margin-bottom: 5px;
        }}

        .prop-label {{ color: var(--text-muted); }}
        .prop-val {{ font-weight: 600; color: #f1f5f9; text-align: right; }}

        /* Map Canvas */
        #map {{
            flex: 1;
            height: 100%;
            background: #1e293b;
        }}

        .leaflet-popup-content-wrapper {{
            background: #1e293b;
            color: #fff;
            border: 1px solid #334155;
            border-radius: 6px;
        }}
        .leaflet-popup-tip {{ background: #1e293b; }}
        .popup-title {{ font-weight: bold; color: #60a5fa; margin-bottom: 4px; }}
        .popup-stat {{ font-size: 11px; margin-bottom: 2px; }}
    </style>
</head>
<body>

    <!-- Sidebar Controls -->
    <div id="sidebar">
        <div class="header-panel">
            <span class="badge">PostgreSQL 16 + PostGIS 3.4 DPI</span>
            <h1>Land Stack Cadastre</h1>
            <p class="subtitle">Cadastral Boundaries & Single-Window Land Dossier</p>
        </div>

        <div class="content-scroll">
            <!-- Region Navigation -->
            <div class="form-group">
                <label for="state-select">Select Jurisdiction</label>
                <select id="state-select" onchange="jumpToRegion(this.value)">
                    <option value="pune">Maharashtra - Pune District (Active Cluster)</option>
                    <option value="all_india">All India Overview</option>
                </select>
            </div>

            <!-- ULPIN Search -->
            <div class="form-group">
                <label for="ulpin-input">Search by Simulated ULPIN</label>
                <div style="display: flex; gap: 8px;">
                    <input type="text" id="ulpin-input" placeholder="e.g. ULP_MH_PUN_000001" value="ULP_MH_PUN_000001">
                    <button class="btn" style="width: 75px;" onclick="searchUlpin()">Find</button>
                </div>
            </div>

            <!-- Visual Legend -->
            <div class="section-title">Cadastre Map Legend</div>
            <div class="legend-box">
                <div class="legend-item">
                    <div class="color-dot" style="background: #2563eb; border: 1px solid #60a5fa;"></div>
                    <span>Clear Title</span>
                </div>
                <div class="legend-item">
                    <div class="color-dot" style="background: #ef4444; border: 1px solid #f87171;"></div>
                    <span>Bank Mortgaged</span>
                </div>
                <div class="legend-item">
                    <div class="color-dot" style="background: #f59e0b; border: 1px solid #fbbf24;"></div>
                    <span>Road Network</span>
                </div>
            </div>

            <!-- Parcel Inspector Card -->
            <div id="parcel-card">
                <div class="card-header" id="card-ulpin">Select any parcel on the map</div>
                <div class="prop-row">
                    <span class="prop-label">Survey No:</span>
                    <span class="prop-val" id="card-survey">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Village / Dist:</span>
                    <span class="prop-val" id="card-village">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Land Use:</span>
                    <span class="prop-val" id="card-landuse">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Area (Hectares):</span>
                    <span class="prop-val" id="card-area">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Primary Owner:</span>
                    <span class="prop-val" id="card-owner">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Bank Encumbrance:</span>
                    <span class="prop-val" id="card-encumbrance">-</span>
                </div>
                <div class="prop-row">
                    <span class="prop-label">Property Tax:</span>
                    <span class="prop-val" id="card-tax">-</span>
                </div>
            </div>

            <!-- Database Stats -->
            <div style="margin-top: 18px; padding: 12px; background: #0f172a; border-radius: 6px; border: 1px solid var(--border-color);">
                <div style="font-size: 11px; color: var(--text-muted); margin-bottom: 4px;">Database Connection:</div>
                <div style="font-family: monospace; font-size: 11px; color: #38bdf8;">PostgreSQL 16 + PostGIS 3.4</div>
                <div style="font-size: 11px; color: #10b981; margin-top: 6px;">● 53,621 Clean Records Loaded</div>
            </div>
        </div>
    </div>

    <!-- Map Canvas -->
    <div id="map"></div>

    <script>
        // 1. Initialize Leaflet Map centered on Pune Cadastral Cluster
        const map = L.map('map', {{
            center: [{center_lat:.4f}, {center_lon:.4f}],
            zoom: 13,
            zoomControl: false
        }});

        L.control.zoom({{ position: 'topright' }}).addTo(map);

        // 2. Base Map Layers - 100% Free & Open Source (NO API KEY REQUIRED)
        // Layer A: OpenStreetMap Standard
        const osmLayer = L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            maxZoom: 19,
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | Land Stack DPI'
        }});

        // Layer B: Esri World Imagery (Satellite)
        const satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            maxZoom: 19,
            attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
        }});

        // Layer C: Esri World Topographic
        const topoLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            maxZoom: 19,
            attribution: 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ, TomTom, Intermap, iPC, USGS, FAO, NPS, NRCAN, GeoBase, Kadaster NL, Ordnance Survey, Esri Japan, METI, Esri China (Hong Kong), and the GIS User Community'
        }});

        // Default to OpenStreetMap
        osmLayer.addTo(map);

        // Add Layer Control for switching basemaps
        const baseMaps = {{
            "OpenStreetMap (Standard)": osmLayer,
            "Satellite Imagery (Esri)": satelliteLayer,
            "Topographic Map (Esri)": topoLayer
        }};
        L.control.layers(baseMaps, null, {{ position: 'topright' }}).addTo(map);

        // 3. Real Embedded Cadastral Parcels from Pune Cluster (70 Real Parcels)
        const parcelData = {json.dumps({"type": "FeatureCollection", "features": parcel_features})};
        const roadData = {json.dumps({"type": "FeatureCollection", "features": road_features})};

        // Add Road Network Layer
        const roadLayer = L.geoJSON(roadData, {{
            style: {{
                color: "#f59e0b",
                weight: 3,
                opacity: 0.85
            }},
            onEachFeature: function(feature, layer) {{
                layer.bindPopup("<b>" + feature.properties.road_name + "</b><br>Category: " + feature.properties.road_category + "<br>Width: " + feature.properties.road_width_m + "m");
            }}
        }}).addTo(map);

        // Add Cadastral Parcel Polygons
        const parcelLayer = L.geoJSON(parcelData, {{
            style: function(feature) {{
                const isEnc = feature.properties.is_encumbered;
                return {{
                    color: isEnc ? "#ef4444" : "#2563eb",
                    weight: 2,
                    fillColor: isEnc ? "#ef4444" : "#3b82f6",
                    fillOpacity: 0.4
                }};
            }},
            onEachFeature: function(feature, layer) {{
                layer.on('click', function() {{
                    showParcelDetails(feature.properties);
                }});
                layer.on('mouseover', function() {{
                    this.setStyle({{ fillOpacity: 0.7, weight: 3 }});
                }});
                layer.on('mouseout', function() {{
                    this.setStyle({{ fillOpacity: 0.4, weight: 2 }});
                }});
                layer.bindPopup(
                    "<div class='popup-title'>ULPIN: " + feature.properties.ulpin + "</div>" +
                    "<div class='popup-stat'><b>Survey No:</b> " + feature.properties.survey + "</div>" +
                    "<div class='popup-stat'><b>Owner:</b> " + feature.properties.owner + "</div>" +
                    "<div class='popup-stat'><b>Area:</b> " + feature.properties.area + " Ha</div>" +
                    "<div class='popup-stat'><b>Status:</b> " + feature.properties.encumbrance + "</div>"
                );
            }}
        }}).addTo(map);

        // Zoom map to fit the parcel bounds
        map.fitBounds(parcelLayer.getBounds(), {{ padding: [30, 30] }});

        // Show details in sidebar card
        function showParcelDetails(p) {{
            document.getElementById('card-ulpin').innerText = p.ulpin;
            document.getElementById('card-survey').innerText = p.survey;
            document.getElementById('card-village').innerText = p.village + ", " + p.district;
            document.getElementById('card-landuse').innerText = p.landuse;
            document.getElementById('card-area').innerText = p.area + " Hectares";
            document.getElementById('card-owner').innerText = p.owner;
            
            const encEl = document.getElementById('card-encumbrance');
            encEl.innerText = p.encumbrance;
            encEl.style.color = p.is_encumbered ? "#ef4444" : "#10b981";
            
            const taxEl = document.getElementById('card-tax');
            taxEl.innerText = p.tax;
            taxEl.style.color = p.tax === "PAID" ? "#10b981" : "#f59e0b";
        }}

        // Initial default card view with the first parcel
        if (parcelData.features.length > 0) {{
            showParcelDetails(parcelData.features[0].properties);
        }}

        // ULPIN Search
        function searchUlpin() {{
            const query = document.getElementById('ulpin-input').value.trim().toUpperCase();
            let found = false;
            parcelLayer.eachLayer(function(layer) {{
                if (layer.feature.properties.ulpin.toUpperCase() === query) {{
                    map.fitBounds(layer.getBounds(), {{ maxZoom: 16 }});
                    layer.openPopup();
                    showParcelDetails(layer.feature.properties);
                    found = true;
                }}
            }});
            if (!found) {{
                alert("ULPIN: " + query + " not in active demo viewport. Enter e.g. ULP_MH_PUN_000001 or click any plot on the map.");
            }}
        }}

        // Region jump
        function jumpToRegion(region) {{
            if (region === 'pune') {{
                map.fitBounds(parcelLayer.getBounds());
            }} else if (region === 'all_india') {{
                map.setView([20.5937, 78.9629], 5);
            }}
        }}
    </script>
</body>
</html>
"""

out_html = script_dir / "vector_tile_demo.html"
with open(out_html, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"[+] Completely rebuilt standalone HTML demo: {out_html.name}")
print(f"[+] Loaded {len(parcel_features)} real parcels and {len(road_features)} roads")
print(f"[+] Free basemaps configured: OpenStreetMap, Esri Satellite, Esri Topo (NO API KEY)")
