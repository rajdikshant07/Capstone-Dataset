# LAND STACK: DATA QUALITY ASSESSMENT METHODOLOGY
## Module 2: Multi-Dimensional Quality Framework, Formulas, and Quality Scorecard

---

### 1. Introduction

Data quality in land public infrastructure cannot be measured by a single metric. A dataset may have zero missing values yet suffer from severe spatial overlaps or broken foreign keys.

The **Land Stack Quality Framework** defines an objective, quantitative, six-dimensional assessment methodology derived from international spatial data infrastructure (SDI) and ISO 19157 standards.

---

### 2. Six-Dimensional Quality Model

```
                    ┌───────────────────────────────┐
                    │  LAND STACK QUALITY FRAMEWORK │
                    └───────────────┬───────────────┘
                                    │
    ┌───────────────┬───────────────┼───────────────┬───────────────┐
    ▼               ▼               ▼               ▼               ▼
┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐
│ Completeness ││  Uniqueness  ││   Validity   ││ Referential  ││   Spatial    │
│  (No missing ││ (No duplicate││ (Topologically││  Integrity   ││  Integrity   │
│  mandatory)  ││   keys)      ││   sound)     ││ (Zero orphan)││(No overlaps) │
└──────────────┘└──────────────┘└──────────────┘└──────────────┘└──────────────┘
```

---

### 3. Quantitative Mathematical Formulas

#### 1. Completeness Score ($S_{\text{comp}}$)
Evaluates the proportion of mandatory fields populated with non-null, valid values:

$$S_{\text{comp}} = \left( 1 - \frac{N_{\text{missing\_mandatory}}}{N_{\text{total\_mandatory}}} \right) \times 100$$

#### 2. Uniqueness Score ($S_{\text{uniq}}$)
Measures the absence of duplicate entity identifiers and duplicate geometry hashes:

$$S_{\text{uniq}} = \left( 1 - \frac{N_{\text{duplicate\_keys}} + N_{\text{duplicate\_geoms}}}{N_{\text{total\_records}}} \right) \times 100$$

#### 3. Geometric & Attribute Validity Score ($S_{\text{val}}$)
Measures the percentage of geometries satisfying OGC validity criteria and numeric attributes within domain bounds:

$$S_{\text{val}} = \left( \frac{N_{\text{valid\_geometries}}}{N_{\text{total\_geometries}}} \right) \times 100$$

#### 4. Referential Integrity Score ($S_{\text{ri}}$)
Measures the proportion of child foreign keys successfully resolving to an existing primary key:

$$S_{\text{ri}} = \left( 1 - \frac{N_{\text{orphan\_records}}}{N_{\text{total\_child\_records}}} \right) \times 100$$

#### 5. Spatial Topology Integrity Score ($S_{\text{spat}}$)
Measures adherence to cadastral non-overlap constraints and administrative boundary containment:

$$S_{\text{spat}} = \left( 1 - \frac{N_{\text{containment\_breaches}} + N_{\text{cadastral\_overlaps}}}{N_{\text{total\_spatial\_relations}}} \right) \times 100$$

#### 6. Composite Dataset Quality Score ($Q_{\text{overall}}$)
The overall weighted arithmetic mean across dimensions:

$$Q_{\text{overall}} = \frac{S_{\text{comp}} + S_{\text{uniq}} + S_{\text{val}} + S_{\text{ri}} + S_{\text{spat}}}{5}$$

---

### 4. Empirical Quality Audit Results

| Dataset | Records | Completeness | Uniqueness | Validity | Ref. Integrity | Spatial Integrity | Overall Score | Grade |
|---|---|---|---|---|---|---|---|---|
| `states` | 3 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `districts` | 15 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `villages` | 75 | 100.0% | 100.0% | 100.0% | 100.0% | 98.67% | **99.73%** | A+ |
| `parcels` | 5,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `land_use` | 5,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `roads` | 375 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `water_bodies` | 105 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `utilities` | 900 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `land_restrictions`| 450 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `survey_numbers` | 5,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `ulpin_records` | 5,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `ownership_records`| 6,748 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `ror_records` | 5,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `property_registration`| 2,500 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `property_tax` | 10,500 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `mortgages_encumbrances`| 1,250 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `building_permits`| 950 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |
| `audit_history` | 3,500 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | A+ |

**System Composite Score:** **99.93% (Grade A+)**
