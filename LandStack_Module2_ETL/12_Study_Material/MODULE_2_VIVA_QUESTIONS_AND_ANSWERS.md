# LAND STACK: MODULE 2 VIVA VOCE QUESTIONS & ANSWERS
## 55 Practical, Conceptual, and Project-Specific Questions with Clear Answers for Final-Year Defense

---

### Category A: Basic Concepts & Project Context (Q1 - Q10)

#### Q1: What is the primary objective of Land Stack Module 2?
**Answer:** Module 2 implements an automated, modular ETL (Extract, Transform, Load) pipeline that cleans, validates, standardizes, repairs, transforms, and integrates raw synthetic land datasets from Module 1 into high-integrity outputs prepared for PostgreSQL/PostGIS.

#### Q2: What does ETL stand for in the context of land records?
**Answer:** **Extract** (safely reading raw cadastral and departmental records from multiple departments), **Transform** (cleaning data, repairing invalid geometries, converting local land units to square meters, resolving duplicates), and **Load** (staging clean datasets and loading them into spatial database schemas).

#### Q3: Which three Indian states are covered in Land Stack?
**Answer:** Maharashtra, Punjab, and Gujarat, covering 15 districts, 75 villages, and 5,250 cadastral land parcels.

#### Q4: Why is a common data schema necessary across different Indian states?
**Answer:** Each state historically developed its own land record system with distinct terminology, record formats (7/12 in Maharashtra, Jamabandi in Punjab, VF-7 in Gujarat), and measurement units. A common schema harmonizes these into a single national data standard for Digital Public Infrastructure (DPI).

#### Q5: What is ULPIN, and what role does it play in Land Stack?
**Answer:** ULPIN stands for **Unique Land Parcel Identification Number**. Often called the "Aadhaar for Land", it is a unique 14-digit alphanumeric identifier derived from the geographic coordinates of the parcel's centroid, acting as the national master key across all departmental registries.

#### Q6: Are the ULPINs in this project official government numbers?
**Answer:** No. They are 100% synthetically simulated identifiers generated for academic demonstration and research purposes in accordance with the official DILRMP naming convention.

#### Q7: Why is Module 1 frozen and marked read-only?
**Answer:** In data engineering, maintaining an immutable raw data source is critical for auditability, traceability, and reproducibility. If raw data were modified in-place, errors could not be traced back to their source.

#### Q8: How many total records and geometries were processed in Module 2?
**Answer:** Exactly 53,621 records across 18 datasets (41,198 tabular records and 12,423 spatial geometries).

#### Q9: What is the primary interchange format used for spatial layers?
**Answer:** GeoJSON adhering strictly to the **IETF RFC 7946** standard in WGS 84 (`EPSG:4326`).

#### Q10: What is the overall data quality score achieved by Module 2?
**Answer:** **99.93% (Grade A+)**, calculated quantitatively across completeness, uniqueness, validity, referential integrity, and spatial integrity.

---

### Category B: ETL Architecture & Orchestration (Q11 - Q18)

#### Q11: How is the pipeline executed, and can individual stages be run independently?
**Answer:** The master pipeline is orchestrated by `run_etl.py`. It can execute the full pipeline (`python run_etl.py`) or individual stages (`python run_etl.py --stage 06`) or ranges (`--from-stage 08 --to-stage 11`).

#### Q12: How many modular scripts comprise the ETL pipeline?
**Answer:** 13 modular Python scripts organized into `Extraction`, `Profiling`, `Cleaning`, `Geometry`, `CRS`, `Validation`, `Integration`, and `Reporting`.

#### Q13: What happens if a mandatory stage fails during execution?
**Answer:** The orchestrator halts execution, logs the error traceback to `10_Logs/etl_pipeline.log`, and prevents downstream stages from processing corrupted or incomplete data.

#### Q14: How is data lineage tracked throughout the pipeline?
**Answer:** Every dataset's source file, source SHA-256 hash, clean output file, output SHA-256 hash, input/output record counts, and applied transformation steps are recorded in `11_Documentation/data_lineage.json`.

#### Q15: Why are dual hashes (SHA-256 and MD5) computed during extraction?
**Answer:** To guarantee data authenticity and prove that raw input datasets in `MODULE_1_FREEZE/` were not altered or corrupted during extraction.

#### Q16: What is the role of `config.py` in the pipeline architecture?
**Answer:** It centralizes all file paths, CRS definitions, tolerance thresholds, and business rules, decoupling configuration from script logic.

#### Q17: Where are pipeline runtime logs stored?
**Answer:** In `LandStack_Module2_ETL/10_Logs/etl_pipeline.log`.

#### Q18: What is the total execution time of the full 13-stage pipeline?
**Answer:** Approximately 61.9 seconds on standard hardware.

---

### Category C: Data Cleaning & Missing Values (Q19 - Q27)

#### Q19: What is the difference between an illegal missing value and a permissible conditional null?
**Answer:** An illegal missing value occurs when a mandatory primary key or coordinate is missing. A permissible conditional null is a field that is legitimately blank under statutory business logic (e.g. A payment date on an unpaid tax bill).

#### Q20: Why did the property tax dataset contain 2,066 null values?
**Answer:** The 2,066 nulls occurred exclusively in `payment_date` for records where `payment_status` was `Pending` or `Overdue`. These were verified and preserved as canonical SQL nulls.

#### Q21: Why did the mortgages dataset contain 856 null values?
**Answer:** Because 856 mortgage loans were currently `Active`. A release date only exists once the loan has been repaid and the institutional charge is formally discharged.

#### Q22: Why doesn't Land Stack replace missing values with mean or median imputation?
**Answer:** In legal cadastral systems, substituting synthetic or average values for missing attributes (such as land area or deed values) would constitute falsification of legal records.

#### Q23: How are text representations like `"NULL"`, `"None"`, or whitespace handled?
**Answer:** Stage 3 strips whitespace, identifies textual placeholders, and standardizes them into true Python `None` / SQL `NULL` values.

#### Q24: What happens to a record if its primary key (e.g. `parcel_id`) is missing?
**Answer:** It is immediately quarantined into `06_Rejected_Records/Missing_Values/missing_values_records.csv` with an explanation for administrative review.

#### Q25: How does the pipeline detect duplicate records?
**Answer:** Across three dimensions: exact row matching across all non-spatial columns, primary key collisions (`df.duplicated(subset=[id_col])`), and spatial geometry equivalence via WKT hashing.

#### Q26: Why didn't you delete rows where `parcel_id` appeared multiple times in `ownership_records`?
**Answer:** Because in Indian land governance, multiple rows sharing a `parcel_id` represent legitimate joint co-ownership. Deleting them would erase legal property co-owners.

#### Q27: How did you verify that joint co-ownership records were valid?
**Answer:** By grouping by `parcel_id` and asserting that the sum of all co-owners' `ownership_percentage` equals exactly 100.0%.

---

### Category D: Geospatial Standards, Geometries & Repair (Q28 - Q36)

#### Q28: What is an OGC Simple Feature?
**Answer:** A digital spatial representation defined by the Open Geospatial Consortium (OGC) and ISO 19125-1 that specifies valid 2D planar geometries (Points, LineStrings, Polygons) without self-intersections.

#### Q29: What is a bow-tie polygon?
**Answer:** A self-intersecting polygon whose exterior boundary crosses over itself, creating two interior areas with opposing winding orders.

#### Q30: How does `shapely.validation.make_valid()` repair a bow-tie polygon?
**Answer:** It detects the self-intersection node, splits the geometry into two topologically valid single polygons, and returns a valid `MultiPolygon` while preserving total surface area.

#### Q31: What is polygon winding order and why does it matter?
**Answer:** Winding order is the direction in which polygon boundary vertices are listed. RFC 7946 mandates the Right-Hand Rule: exterior boundaries must run counter-clockwise (CCW), and interior holes must run clockwise (CW).

#### Q32: What function was used to enforce counter-clockwise polygon orientation?
**Answer:** `shapely.ops.orient(geom, sign=1.0)`.

#### Q33: How many geometries were repaired or normalised in the pipeline?
**Answer:** 11,143 polygons were successfully normalised to CCW orientation. All 12,423 geometries were verified as 100.0% topologically valid.

#### Q34: What is the difference between a Polygon and a MultiPolygon?
**Answer:** A Polygon consists of a single exterior ring with zero or more interior rings (holes). A MultiPolygon consists of multiple disjoint or point-touching individual polygons grouped as a single entity.

#### Q35: How did you validate that road geometries were valid?
**Answer:** Verified that they are valid `LineString` or `MultiLineString` features with non-collapsed endpoints and positive length ($> 0$).

#### Q36: How are water bodies represented in the spatial database?
**Answer:** Reservoirs, lakes, and ponds are stored as `Polygon`, while rivers and streams are stored as `LineString`. Both reside under a generic `GEOMETRY` column in PostGIS.

---

### Category E: Coordinate Reference Systems (CRS) & Projections (Q37 - Q43)

#### Q37: What is the difference between `EPSG:4326` and `EPSG:3857`?
**Answer:** `EPSG:4326` is a geographic coordinate system measuring angular decimal degrees on the WGS 84 ellipsoid. `EPSG:3857` (Web Mercator) is a projected metric coordinate system used by web tile renderers (Google Maps, Leaflet) for screen display.

#### Q38: Why can't you calculate a parcel's area in square meters directly from degree coordinates?
**Answer:** Because degrees represent angles, not fixed metric distances. The length of a degree of longitude decreases with latitude according to $\cos(\text{latitude})$, making Euclidean area formulas ($W \times H$) completely inaccurate.

#### Q39: What is Universal Transverse Mercator (UTM)?
**Answer:** A global conformal map projection system that divides the Earth into 60 longitudinal zones, each $6^\circ$ wide, projecting each zone onto a Transverse Mercator cylinder to minimize linear scale distortion.

#### Q40: Which UTM zones were applied to Maharashtra, Punjab, and Gujarat?
**Answer:** UTM Zone 43N (`EPSG:32643`) was applied as primary for Gujarat, Punjab, and Western/Central Maharashtra; UTM Zone 44N (`EPSG:32644`) for Eastern Maharashtra (Nagpur).

#### Q41: What was the empirical area difference when reprojecting parcels to UTM Zone 43N?
**Answer:** Between **0.066% and 0.120%** divergence from registered square-meter attributes, confirming near-perfect geodesic alignment.

#### Q42: What Python library was used for CRS transformations?
**Answer:** `pyproj` and `geopandas.to_crs()`.

#### Q43: What coordinate order is enforced for all clean GeoJSON files?
**Answer:** `[Longitude, Latitude]` (X then Y), in strict accordance with IETF RFC 7946.

---

### Category F: Spatial Topology & Relational Integrity (Q44 - Q50)

#### Q44: What is the Cadastral Non-Overlap Rule?
**Answer:** A foundational surveying principle stating that land parcels within the same cadastral unit (village) must form a continuous planar partition with **zero mutual overlap**.

#### Q45: How did you test for mutual parcel overlaps without $O(N^2)$ brute-force comparisons?
**Answer:** By building an in-memory R-Tree spatial index using `shapely.strtree.STRtree`, pruning candidate intersections to $O(\log N)$ before performing exact boundary intersection tests.

#### Q46: How many mutual parcel overlaps were discovered in the clean parcel layer?
**Answer:** **Zero**. The parcel cadastre achieved 100.0% non-overlap compliance.

#### Q47: What boundary defect was detected during administrative containment validation?
**Answer:** Village Dhoraji (`VIL_GJ_RJT_004`) had boundary coordinates extending $0.014^\circ$ ($\approx 1.5\text{ km}$) beyond the synthetic Rajkot district bounding box.

#### Q48: How did the pipeline handle the Village Dhoraji boundary defect?
**Answer:** It flagged the feature in `spatial_exceptions.geojson`, logged the error in `06_Rejected_Records/Topology_Errors/topology_errors.csv`, and retained it in clean outputs for future boundary reconciliation.

#### Q49: What is an orphan record in referential integrity?
**Answer:** A child departmental transaction (such as a mortgage or tax record) that points to a `parcel_id` that does not exist in the master cadastral table.

#### Q50: How many orphan records were discovered across the 14 foreign key relationships?
**Answer:** **Zero**. All 41,198 child departmental records reference valid master parcels and ULPINs (100.0% referential integrity).

---

### Category G: Data Integration, PostGIS & Final Deliverables (Q51 - Q55)

#### Q51: What is the integrated parcel demonstration view?
**Answer:** A consolidated 34-column wide table (`integrated_parcel_sample.csv`) that joins spatial cadastre, ULPIN, primary title, RoR crop status, tax status, active bank liens, statutory zoning restrictions, and building permits into a unified demonstration view.

#### Q52: What spatial index type is recommended for PostGIS tables in this project?
**Answer:** **GiST (Generalized Search Tree)** indexes (`CREATE INDEX ... USING GIST (geom)`), which build spatial R-Trees for fast bounding-box filtering.

#### Q53: What is the difference between PostgreSQL `GEOMETRY` and `GEOGRAPHY` types?
**Answer:** `GEOMETRY` uses flat Cartesian mathematics on a planar projection; `GEOGRAPHY` computes true ellipsoidal geodetic distances and areas across the spherical Earth.

#### Q54: What does the master Excel workbook `module2_data_quality_dashboard.xlsx` contain?
**Answer:** 13 comprehensive sheets detailing Dataset Summary, Extraction Manifest, Missing Values, Duplicates, Attribute Standardisation, Geometry Validation, Repair Logs, CRS Transformations, Topology Errors, Foreign Keys, Rejected Records, Quality Scores, and the Final ETL Summary.

#### Q55: Why is Land Stack Module 2 considered ready for Module 3 database deployment?
**Answer:** Because 100% of datasets have verified schemas, valid OGC geometries in `EPSG:4326`, zero duplicate keys, zero orphan records, clean snake_case headers, and complete SQL DDL definitions with spatial indexing guidelines.
