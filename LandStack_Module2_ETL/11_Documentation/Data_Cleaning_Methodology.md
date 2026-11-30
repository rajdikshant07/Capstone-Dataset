# LAND STACK: DATA CLEANING METHODOLOGY
## Module 2: Missing Values, Deduplication, and Attribute Standardisation Framework

---

### 1. Overview and Core Philosophy

In land administration data engineering, careless cleaning routines (such as automated forward-filling of missing coordinates or blanket deduplication based on survey numbers) can lead to illegal title attribution, boundary corruptions, and invalidation of legal records.

The **Land Stack Data Cleaning Methodology** adheres to the following core tenets:
1. **Never Fabricate Cadastral Identifiers:** Primary keys (`parcel_id`, `simulated_ulpin`, `owner_id`, `state_id`, `district_id`, `village_id`) are immutable. If missing, records are quarantined in `06_Rejected_Records/`, never synthesized.
2. **Preserve Legitimate Business Nulls:** Missing values must be evaluated against the statutory context of the record. Conditional nulls are explicitly retained as canonical SQL `NULL` values rather than filled with arbitrary defaults.
3. **Protect Longitudinal & Co-Ownership Multiplicity:** A cadastre is not a simple 1:1 database. Parcels routinely possess multiple co-owners, multi-year property tax assessments, and sequential deed transfers. Deduplication must differentiate between erroneous duplication and legitimate historical transactions.

---

### 2. Field-Specific Missing Value Handling Rules

| Dataset | Column Name | Mandatory / Conditional | Permitted Business Condition | Action Taken |
|---|---|---|---|---|
| `parcels` | `parcel_id` | Mandatory Primary Key | None | Zero tolerance; quarantine if null |
| `parcels` | `simulated_ulpin` | Mandatory Identifier | None | Zero tolerance; quarantine if null |
| `parcels` | `area_sq_m` | Mandatory Numeric | Must be $> 0$ | Verified against spatial polygon area |
| `property_tax` | `payment_date` | Conditional Null | Permitted when `payment_status` is `Pending` or `Overdue` | Retained as canonical `NULL`, logged under rule `CONDITIONAL_NULL_PERMISSIBLE` |
| `mortgages_encumbrances` | `release_date` | Conditional Null | Permitted when `encumbrance_status` is `Active` | Retained as canonical `NULL` |
| `building_permits` | `approval_date` | Conditional Null | Permitted when `approval_status` is `Pending Review` | Retained as canonical `NULL` |
| `land_restrictions` | `expiry_date` | Conditional Null | Permitted for perpetual restrictions (CRZ, Forest buffer) | Retained as canonical `NULL` |

---

### 3. Multi-Dimensional Deduplication Protocol

Deduplication in Land Stack is executed across four distinct operational dimensions:

```
                  ┌───────────────────────────────┐
                  │    DEDUPLICATION PIPELINE     │
                  └───────────────┬───────────────┘
                                  │
         ┌────────────────────────┼────────────────────────┐
         │                        │                        │
         ▼                        ▼                        ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│ Exact Duplicates │    │  Identifier Dups │    │ Spatial Dups     │
│ (All non-geom    │    │ (Primary Key /   │    │ (WKT / Hash of   │
│  attributes)     │    │  ULPIN collisions│    │  Geometry)       │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

#### Disambiguation Rules:
1. **Ownership Records (`ownership_records`):** Multiple entries sharing the same `parcel_id` represent joint co-ownership. These are validated by checking $\sum \text{percentage} = 100.0\%$.
2. **Property Tax (`property_tax`):** Multiple entries sharing the same `parcel_id` represent longitudinal multi-year assessments (e.g. FY 2022-23 and FY 2023-24). These are partitioned by `financial_year`.
3. **Audit History (`audit_history`):** Sequential mutation records represent chronological audit events. These are partitioned by `timestamp`.

---

### 4. Attribute Standardisation & Unit Normalisation

#### Casing & Header Standards
All column names are converted to lowercase `snake_case` using regular expression tokenization:
- `Parcel ID` $\rightarrow$ `parcel_id`
- `Survey Number` $\rightarrow$ `survey_number`
- `Land Use Category` $\rightarrow$ `land_use_category`

#### State-Specific Unit Harmonisation
India's diverse state revenue units are mapped to metric SI square meters ($m^2$) according to established statutory ratios:

| State | Historical Local Unit | Statutory Metric Equivalent | Standardised Column |
|---|---|---|---|
| **Maharashtra** | 1 Hectare | $10,000.00\text{ m}^2$ | `area_sq_m` |
| **Maharashtra** | 1 Are (R) | $100.00\text{ m}^2$ | `area_sq_m` |
| **Punjab** | 1 Kanal | $505.857\text{ m}^2$ | `area_sq_m` |
| **Punjab** | 1 Marla | $25.2929\text{ m}^2$ | `area_sq_m` |
| **Gujarat** | 1 Vigha | $2,378.00\text{ m}^2$ | `area_sq_m` |
| **Gujarat** | 1 Hectare | $10,000.00\text{ m}^2$ | `area_sq_m` |

---

### 5. Exception & Quarantine Register

Any record failing mandatory validation is automatically diverted to `06_Rejected_Records/` with a complete audit trail:
- Source dataset name
- Record identifier
- Error category (e.g. `MISSING_MANDATORY_IDENTIFIER`, `HIERARCHY_CONTAINMENT_BREACH`)
- Timestamp and pipeline stage
- Resolution recommendation.
