# LAND STACK: MODULE 2 PYTHON CODE EXPLANATION
## A Beginner-Friendly Walkthrough of All ETL Scripts for Final-Year B.Tech CSE Defense

---

### Introduction

This guide walks you step-by-step through the Python scripts powering **Land Stack Module 2**. It is written assuming beginner-to-intermediate knowledge of Python and GIS, explaining:
- What each script does and why.
- Which libraries are called and what their methods do.
- How inputs turn into outputs.
- How to troubleshoot common errors during evaluation or live demos.

---

### Master Script Index

1. `config.py` — Central Path, CRS & Business Rule Registry
2. `run_etl.py` — Master Pipeline Orchestrator CLI
3. `01_extract_data.py` — Ingestion & Cryptographic Verification
4. `02_profile_data.py` — Statistical Profiling & Health Inspection
5. `03_handle_missing_values.py` — Missing Value Audit & Imputation Rules
6. `04_detect_duplicates.py` — Deduplication & Longitudinal Preservation
7. `05_standardise_attributes.py` — Casing, Datatypes & Metric Conversion
8. `06_validate_geometries.py` — Shapely OGC Geometry Screening
9. `07_repair_geometries.py` — Polygon Normalisation & `make_valid()`
10. `08_transform_crs.py` — Geodesic & UTM Metric Projections
11. `09_validate_topology.py` — Cadastral Overlap & Administrative Hierarchy
12. `10_validate_referential_integrity.py` — Foreign Key & Relational Schema
13. `11_integrate_datasets.py` — Cross-Departmental 34-Column Unified View
14. `12_generate_clean_outputs.py` — Clean File Serialization & Data Lineage
15. `13_generate_quality_reports.py` — Matplotlib Visualisations & 13-Sheet Excel Dashboard

---

### 1. `config.py` — Central Configuration

#### Purpose
`config.py` provides a single source of truth for the entire project. Instead of hardcoding file paths, CRS codes, or tolerance values inside every script, they are declared here. If file locations change, updating `config.py` fixes the entire pipeline.

#### Key Code Components
```python
# Automatic directory detection
MODULE2_DIR = Path(__file__).resolve().parent

# Checks if MODULE_1_FREEZE exists in parent or current workspace
potential_m1_paths = [
    MODULE2_DIR.parent / "MODULE_1_FREEZE",
    Path("D:/LandStack/MODULE_1_FREEZE"),
]
```

#### Important Parameters Explained
- `STANDARD_GEOGRAPHIC_CRS = "EPSG:4326"`: International standard for geographic coordinates (WGS 84).
- `STATE_PROJECTED_CRS`: Dictionary mapping each Indian state to its conformal Universal Transverse Mercator (UTM) zone (e.g. `EPSG:32643` for Zone 43N).
- `MANDATORY_IDENTIFIERS`: List of critical entity primary keys (`parcel_id`, `simulated_ulpin`, etc.) that can never be null.

---

### 2. `run_etl.py` — Master Pipeline Orchestrator

#### Purpose
`run_etl.py` acts as the command-line controller. It runs all 13 stages in strict dependency order, measures their execution times, logs all output to `10_Logs/etl_pipeline.log`, and prints a clean summary table.

#### Important Functions
- `run_pipeline(selected_stage, from_stage, to_stage)`: Loops through the list of stages and launches them using `subprocess.run()`.
- `log_message(msg, log_fp)`: Simultaneously prints messages to the console screen and writes them to the log file.

#### Command-Line Usage
```powershell
# Run the full pipeline
python run_etl.py

# Run only stage 6
python run_etl.py --stage 06

# Run from stage 8 to stage 12
python run_etl.py --from-stage 08 --to-stage 12
```

#### Troubleshooting Tip
If a stage fails with `ModuleNotFoundError: No module named 'config'`, ensure you run the script from inside the `LandStack_Module2_ETL` directory or verify that `sys.path.insert(0, ...)` is present at the top of the script.

---

### 3. `01_extract_data.py` — Ingestion & Cryptographic Verification

#### Purpose
Non-destructively reads all 18 input datasets from `MODULE_1_FREEZE/` without altering them, calculates their SHA-256 and MD5 cryptographic hashes, and compares them against the freeze manifest to prove zero tampering.

#### Important Functions
- `compute_checksums(file_path)`: Reads the file in 64 KB blocks and computes both SHA-256 and MD5 hashes simultaneously:
  ```python
  def compute_checksums(file_path):
      sha256_hash = hashlib.sha256()
      with open(file_path, "rb") as f:
          for byte_block in iter(lambda: f.read(65536), b""):
              sha256_hash.update(byte_block)
      return sha256_hash.hexdigest()
  ```

#### Expected Output
Generates `02_Extracted_Data/Extraction_Summary/extraction_summary.json` and `extracted_manifest.csv`.

---

### 4. `02_profile_data.py` — Data Profiling

#### Purpose
Calculates descriptive statistics, column types, null counts, distinct cardinalities, and geographic bounding boxes across all 18 datasets before any cleaning script runs.

#### Important Methods Used
- `df.isnull().sum()`: Counts missing values per column.
- `df.nunique()`: Counts distinct values to verify primary key uniqueness.
- `gdf.total_bounds`: Retrieves `[minx, miny, maxx, maxy]` coordinates for spatial datasets.

#### Expected Output
Outputs 18 individual JSON files in `03_Profiled_Data/Dataset_Profiles/` and master reports in `dataset_profile.xlsx`.

---

### 5. `03_handle_missing_values.py` — Missing Value Handling

#### Purpose
Audits missing values and applies field-specific business rules. Preserves legitimate conditional nulls (pending tax payments, active loan release dates) while quarantining any record with missing primary keys.

#### Step-by-Step Code Explanation
1. Checks for empty or null geometries (`df.geometry.isnull() | df.geometry.is_empty`).
2. Checks for textual placeholders:
   ```python
   is_blank = series.astype(str).str.strip().isin(["", "NULL", "None", "nan", "NaN", "N/A"])
   null_mask = series.isnull() | is_blank
   ```
3. If the column is in `MANDATORY_IDENTIFIERS`, records are quarantined in `missing_values_records.csv`.
4. If the column is in `PERMISSIBLE_CONDITIONAL_NULLS`, records are validated against their condition field (e.g. `payment_status == 'Pending'`) and preserved.

---

### 6. `04_detect_duplicates.py` — Duplicate Detection

#### Purpose
Detects exact row duplicates, primary key collisions, and identical spatial geometries.

#### Code Logic
- Exact: `df.duplicated(subset=cols_for_exact)`
- Key: `df.duplicated(subset=[id_col])`
- Spatial: Converts geometries to Well-Known Text (WKT) rounded to 6 decimal places and checks for duplicates:
  ```python
  geom_wkt = df.geometry.apply(lambda g: dumps(g, rounding_precision=6))
  spatial_dup_mask = geom_wkt.duplicated()
  ```

---

### 7. `05_standardise_attributes.py` — Attribute Standardisation

#### Purpose
Converts column headers to lowercase `snake_case`, formats dates to ISO 8601 (`YYYY-MM-DD`), standardizes state names and land-use categories, and sets up state unit conversion factors.

#### Key Helper Function
```python
def to_snake_case(col_name):
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', col_name.strip())
    s = re.sub(r'([a-z\d])([A-Z])', r'\1_\2', s)
    s = re.sub(r'[-\s]+', '_', s)
    return s.lower()
```

---

### 8. `06_validate_geometries.py` — Geometry Validation

#### Purpose
Audits every geometry against OGC Simple Features specifications using Shapely.

#### Key Code Snippet
```python
if not geom.is_valid:
    reason = explain_validity(geom)
    invalid_features.append({"error_type": "TOPOLOGY_INVALID", "explanation": reason})
```
- `explain_validity(geom)` returns human-readable explanations such as `"Self-intersection at (73.85, 18.52)"`.

---

### 9. `07_repair_geometries.py` — Geometry Repair & Normalisation

#### Purpose
Applies `shapely.validation.make_valid()` to reconstruct self-intersecting polygons and normalizes polygon winding order (CCW exterior, CW interior).

#### Key Functions
- `shapely.ops.orient(geom, sign=1.0)`: Enforces counter-clockwise winding order.
- `make_valid(geom)`: Decomposes self-intersecting polygons into valid MultiPolygons while conserving bounded area.

---

### 10. `08_transform_crs.py` — CRS Transformation

#### Purpose
Verifies coordinate bounds for India (Lon 68°–97.5°E, Lat 8°–37.5°N) and evaluates state-specific metric UTM projections using `pyproj`.

#### Metric Projection Snippet
```python
# Reproject to UTM Zone 43N (meters)
utm_parcels = state_parcels.to_crs("EPSG:32643")
calc_area_sq_m = utm_parcels.geometry.area
```
Calculates divergence percentage between projected area and registered area attribute.

---

### 11. `09_validate_topology.py` — Topology & Hierarchy Containment

#### Purpose
Enforces cadastral non-overlap constraints and administrative boundary containment (Parcels $\subseteq$ Villages $\subseteq$ Districts $\subseteq$ States).

#### Spatial Indexing (STRtree)
```python
from shapely.strtree import STRtree

# Build R-Tree index in memory for fast spatial query
v_tree = STRtree(v_parcels.geometry)
for i, geom_a in enumerate(v_parcels.geometry):
    potential_matches = v_tree.query(geom_a)
    for j in potential_matches:
        if i < j:
            inter = geom_a.intersection(v_parcels.geometry.iloc[j])
            if inter.area > 1e-7:
                # Flag mutual cadastral overlap
```

---

### 12. `10_validate_referential_integrity.py` — Referential Integrity

#### Purpose
Checks 14 foreign key relationships connecting departmental registers to master parcels and simulated ULPINs.

#### Key Code
```python
# Check if any child parcel_id does not exist in master parcels
orphans = child_df[~child_df["parcel_id"].isin(valid_parcel_ids)]
```

---

### 13. `11_integrate_datasets.py` — Cross-Departmental Integration

#### Purpose
Performs sequential left joins on master cadastral parcels using `parcel_id` to create a 34-column consolidated view (`integrated_parcel_sample.csv`).

#### Join Pipeline
```python
integrated_df = parcels_gdf.merge(lu_subset, on="parcel_id", how="left")
integrated_df = integrated_df.merge(owner_agg, on="parcel_id", how="left")
integrated_df = integrated_df.merge(ror_subset, on="parcel_id", how="left")
integrated_df = integrated_df.merge(tax_subset, on="parcel_id", how="left")
integrated_df = integrated_df.merge(mort_subset, on="parcel_id", how="left")
integrated_df = integrated_df.merge(restr_subset, on="parcel_id", how="left")
integrated_df = integrated_df.merge(perm_subset, on="parcel_id", how="left")
```

---

### 14. `12_generate_clean_outputs.py` — Clean File Serialization

#### Purpose
Saves final cleaned GeoJSON files to `05_Cleaned_Geospatial_Data/` and CSV files to `04_Cleaned_Tabular_Data/`. Generates `data_lineage.json` and exception management files.

---

### 15. `13_generate_quality_reports.py` — Quality Assessment & Dashboard

#### Purpose
Calculates quantitative scores across 5 dimensions, renders 10 high-resolution Matplotlib charts (300 DPI) in `08_Visualisations/Charts/`, and compiles the 13-sheet master workbook `13_Final_Deliverables/module2_data_quality_dashboard.xlsx`.

---

### Summary Troubleshooting Guide for Viva Demonstration

| Issue / Error | Likely Cause | Solution |
|---|---|---|
| `FileNotFoundError: MODULE_1_FREEZE not found` | Path incorrect | Check `config.py` path settings |
| `TypeError: Object of type bool_ is not JSON serializable` | NumPy boolean returned | Cast to native Python `bool()` |
| `UserWarning: set_ticklabels() without fixed ticks` | Missing `ax.set_xticks()` | Add `ax.set_xticks(range(len(...)))` before setting labels |
| `DeprecationWarning: inplace keyword in rename` | Pandas 3+ deprecation | Use `df = df.rename(...)` instead of `inplace=True` |
