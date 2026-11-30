# Land Stack: Enterprise Entity-Relationship Diagram (ERD) & Database Models

**Module 3 / Phase 3:** PostgreSQL 16 + PostGIS 3.4 Spatial Database  
**Author:** Geospatial Database Architect & Data Engineer (Member 3)  
**Total Tables:** 18  
**Spatial Layers:** 9 PostGIS 2D Geometry Layers  

---

## 1. Visual Entity-Relationship Diagram (Mermaid)

```mermaid
erDiagram
    %% =========================================================================
    %% 1. ADMINISTRATIVE HIERARCHY
    %% =========================================================================
    states ||--o{ districts : "contains (1:N)"
    districts ||--o{ villages : "contains (1:N)"
    villages ||--o{ parcels : "contains (1:N)"

    states {
        string state_id PK
        string state_code UK
        string state_name
        string state_abbr
        float ref_latitude
        float ref_longitude
        geometry geometry "Polygon (4326)"
    }

    districts {
        string district_id PK
        string district_code
        string district_name
        string state_id FK
        geometry geometry "Polygon (4326)"
    }

    villages {
        string village_id PK
        string village_code
        string village_name
        string district_id FK
        string state_id FK
        geometry geometry "Polygon (4326)"
    }

    %% =========================================================================
    %% 2. MASTER CADASTRE & IDENTIFICATION
    %% =========================================================================
    parcels ||--|| ulpin_records : "identifies (1:1)"
    parcels ||--|| survey_numbers : "demarcates (1:1)"
    parcels ||--|| land_use : "classifies (1:1)"

    parcels {
        string parcel_id PK
        string simulated_ulpin UK
        string survey_number
        string sub_survey_number
        string village_id FK
        string district_id FK
        string state_id FK
        numeric area_sq_m
        numeric area_hectares
        geometry geometry "Polygon (4326)"
    }

    ulpin_records {
        string ulpin PK
        string parcel_id FK
        string state_code
        string district_code
        string village_code
        float centroid_lat
        float centroid_lon
    }

    survey_numbers {
        string survey_id PK
        string survey_number
        string sub_survey_number
        string full_survey_reference
        string parcel_id FK
        int survey_year
    }

    %% =========================================================================
    %% 3. SPATIAL INFRASTRUCTURE & RESTRICTIONS
    %% =========================================================================
    villages ||--o{ roads : "services (1:N)"
    villages ||--o{ water_bodies : "drains (1:N)"
    parcels ||--o{ utilities : "traversed_by (1:N)"
    parcels ||--o{ land_restrictions : "encumbered_by (1:N)"

    land_use {
        string land_use_id PK
        string parcel_id FK
        string land_use_category
        string land_use_subcategory
        float confidence_score
        geometry geometry "Polygon (4326)"
    }

    roads {
        string road_id PK
        string road_name
        string road_category
        string village_id FK
        numeric road_width_m
        geometry geometry "LineString (4326)"
    }

    water_bodies {
        string waterbody_id PK
        string waterbody_name
        string waterbody_type
        string village_id FK
        geometry geometry "Geometry (4326)"
    }

    utilities {
        string utility_id PK
        string utility_type
        string parcel_id FK
        string operational_status
        geometry geometry "Geometry (4326)"
    }

    land_restrictions {
        string restriction_id PK
        string parcel_id FK
        string restriction_type
        date effective_date
        date expiry_date
        geometry geometry "Polygon (4326)"
    }

    %% =========================================================================
    %% 4. DEPARTMENTAL REGISTRIES
    %% =========================================================================
    parcels ||--o{ ownership_records : "owned_by (1:N)"
    parcels ||--o{ ror_records : "recorded_in (1:N)"
    parcels ||--o{ property_registration : "transacted_via (1:N)"
    parcels ||--o{ property_tax : "assessed_for (1:N)"
    parcels ||--o{ mortgages_encumbrances : "pledged_for (1:N)"
    parcels ||--o{ building_permits : "approved_for (1:N)"
    parcels ||--o{ audit_history : "tracked_in (1:N)"

    ownership_records {
        string owner_id PK
        string parcel_id FK
        string owner_name
        string ownership_type
        numeric ownership_percentage
        string ownership_status
    }

    ror_records {
        string ror_id PK
        string parcel_id FK
        string survey_number
        string tenure_type
        string irrigation_status
        string land_classification
    }

    property_registration {
        string registration_id PK
        string parcel_id FK
        string deed_number
        string deed_type
        date registration_date
        numeric transaction_value_inr
    }

    property_tax {
        string tax_id PK
        string parcel_id FK
        string financial_year
        numeric total_payable_inr
        string payment_status
        date payment_date
    }

    mortgages_encumbrances {
        string encumbrance_id PK
        string parcel_id FK
        string lender_name
        numeric loan_amount_inr
        string encumbrance_status
        date mortgage_date
    }

    building_permits {
        string permit_id PK
        string parcel_id FK
        string permit_type
        numeric proposed_construction_area_sq_m
        string approval_status
        date application_date
    }

    audit_history {
        string audit_id PK
        string parcel_id FK
        string operation_type
        string table_name
        text old_value
        text new_value
        timestamp timestamp
    }
```

---

## 2. Relational Cardinality & Referential Integrity Matrix

| Parent Table | Child Table | Relationship | Foreign Key Column | Delete Cascade Rule | Business Meaning |
|---|---|---|---|---|---|
| `states` | `districts` | 1 : N | `state_id` | RESTRICT | A state contains multiple administrative districts. |
| `districts` | `villages` | 1 : N | `district_id` | RESTRICT | A district contains multiple revenue villages. |
| `villages` | `parcels` | 1 : N | `village_id` | RESTRICT | A village bounds hundreds of cadastral parcels. |
| `parcels` | `ulpin_records` | 1 : 1 | `parcel_id` | RESTRICT | Exactly one unique simulated ULPIN per parcel. |
| `parcels` | `survey_numbers` | 1 : 1 | `parcel_id` | RESTRICT | Primary cadastral survey reference mapping. |
| `parcels` | `land_use` | 1 : 1 | `parcel_id` | RESTRICT | Agro-economic classification per parcel. |
| `villages` | `roads` | 1 : N | `village_id` | RESTRICT | Public road network servicing the village cadastre. |
| `villages` | `water_bodies` | 1 : N | `village_id` | RESTRICT | Natural and man-made water drainage network. |
| `parcels` | `utilities` | 1 : N | `parcel_id` | RESTRICT | Pipelines, electric lines, and public infrastructure. |
| `parcels` | `land_restrictions`| 1 : N | `parcel_id` | RESTRICT | Statutory protection zones (CRZ, Defense, Forest). |
| `parcels` | `ownership_records`| 1 : N | `parcel_id` | RESTRICT | Co-ownership and single ownership shares. |
| `parcels` | `ror_records` | 1 : N | `parcel_id` | RESTRICT | Annual tenancy and cultivation ledger (7/12, Jamabandi). |
| `parcels` | `property_registration` | 1 : N | `parcel_id` | RESTRICT | Title deed transfers, sale deeds, and registrations. |
| `parcels` | `property_tax` | 1 : N | `parcel_id` | RESTRICT | Annual municipal/panchayat tax assessments. |
| `parcels` | `mortgages_encumbrances` | 1 : N | `parcel_id` | RESTRICT | Bank mortgages and financial charges. |
| `parcels` | `building_permits` | 1 : N | `parcel_id` | RESTRICT | Construction planning clearances and municipal permits. |
| `parcels` | `audit_history` | 1 : N | `parcel_id` | RESTRICT | Immutable mutation ledger capturing all changes. |
