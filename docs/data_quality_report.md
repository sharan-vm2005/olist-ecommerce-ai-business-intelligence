# Olist E-Commerce Analytics — Data Quality Report

## 1. Project Overview

This report documents the data profiling, validation, cleaning, and quality checks performed on the Olist E-Commerce dataset.

The objective is to ensure that the data used in the PostgreSQL analytics layer is reliable, consistent, and suitable for business analysis.

## 2. Data Sources

The project uses eight source datasets:

- Customers
- Orders
- Order Items
- Order Payments
- Products
- Sellers
- Product Category Translation
- Order Reviews

## 3. Data Quality Checks

The following checks were performed:

- Missing value analysis
- Duplicate record detection
- Primary key and composite key validation
- Foreign key relationship validation
- Invalid value detection
- Timestamp consistency checks
- Referential integrity checks

## 4. Staging Validation Summary

### 4.1 Record Counts

| Dataset | Raw Records | Accepted Records | Rejected Records |
|---|---:|---:|---:|
| Customers | 99,441 | 99,441 | 0 |
| Orders | 99,441 | 99,441 | 0 |
| Order Items | 112,650 | 112,650 | 0 |
| Order Payments | 103,886 | 103,875 | 11 |
| Products | 32,951 | 32,945 | 6 |
| Sellers | 3,095 | 3,095 | 0 |
| Category Translation | 71 | 71 | 0 |
| Reviews | 99,224 | 99,224 | 0 |
| **Total** | **550,759** | **550,742** | **17** |

### 4.2 Rejected Records

**Order Payments — 11 rejected records**

- 9 records had zero payment values.
- 2 credit card records had zero installments.

**Products — 6 rejected records**

- Six products had invalid or missing physical attributes.
- Twenty-six order items referenced these rejected products.

### 4.3 Important Data Quality Decisions

- Missing optional order timestamps were preserved rather than automatically deleted.
- 1,382 orders were flagged for timestamp inconsistencies:
  - 1,359 had carrier timestamps earlier than approval timestamps.
  - 23 had customer delivery timestamps earlier than carrier handoff timestamps.
- Repeated review IDs were preserved because they can legitimately be associated with multiple orders.
- 261,831 exact duplicate rows were identified in the geolocation dataset. Geolocation was excluded from the eight-table staging pipeline.
- All 112,650 order items were retained in the analytics fact table. Twenty-six records have NULL product keys because their corresponding products were rejected during staging validation.

## 5. PostgreSQL Analytics Validation

After loading the staging data into PostgreSQL, the analytics schema was validated to confirm that the dimension and fact tables contained the expected records.

### 5.1 Analytics Table Record Counts

| Analytics Table | Records |
|---|---:|
| dim_customers | 99,441 |
| dim_products | 32,945 |
| dim_sellers | 3,095 |
| dim_date | 774 |
| fact_order_items | 112,650 |
| fact_payments | 103,875 |
| fact_reviews | 99,224 |

### 5.2 Referential Integrity

- Customer, seller, and date keys were mapped to their respective dimensions.
- Product mapping was validated using a LEFT JOIN to preserve all order items.
- Twenty-six order items have NULL product keys because their corresponding products were rejected during staging validation.
- The fact tables retain their intended level of detail:
  - Order items: one row per order and item.
  - Payments: one row per order and payment sequence.
  - Reviews: one row per source review record.

## 6. Aggregation Considerations

Order items and payments were kept in separate fact tables because they have different levels of detail.

Joining them directly can multiply rows for orders containing multiple items and multiple payments, resulting in inflated revenue calculations.

Business metrics were therefore calculated using the appropriate fact table.

## 7. Automated Testing with Pytest

Automated data validation tests were implemented using Python and pytest.

### 7.1 Test Coverage

| Test Category | Number of Tests | Result |
|---|---:|---|
| Accepted staging datasets | 8 | Passed |
| Rejected records | 2 | Passed |
| Timestamp anomaly records | 1 | Passed |
| **Total** | **11** | **11 Passed** |

### 7.2 Validation Rules

The automated tests check:

- Expected record counts
- Missing primary identifiers
- Unique customer, order, product, and seller IDs
- Duplicate composite keys
- Positive payment values
- Preservation of repeated review IDs
- Expected rejected-record counts
- Timestamp anomaly counts

### 7.3 Test Execution

Command:

```bash
python -m pytest tests/test_staging_data.py -v
```

Result: **11 passed**

These tests provide regression checks to detect unexpected changes in the staging datasets.

## 8. Final Conclusion

The project includes raw data profiling, staging validation, rejected-record handling, PostgreSQL loading, dimensional modelling, analytics validation, and automated testing.

Data quality issues were documented transparently, and records were preserved wherever possible without compromising the reliability of the analytics layer.

The combination of data validation, structured PostgreSQL tables, and automated tests provides a reliable foundation for business analysis and dashboard development.
