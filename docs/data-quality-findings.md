# Data quality findings

The checks below were run against the nine supplied Olist CSV files.

## Dataset profile

| File | Rows | Notable issue |
|---|---:|---|
| Customers | 99,441 | 96,096 unique customer identities |
| Geolocation | 1,000,163 | 261,831 exact duplicate rows; 19,015 postal-code prefixes |
| Order items | 112,650 | 98,666 distinct orders; expected one-to-many grain |
| Payments | 103,886 | 99,440 distinct orders; expected one-to-many grain |
| Reviews | 99,224 | 98,673 distinct orders; multiple reviews for some orders |
| Orders | 99,441 | Delivery timestamp missing for some non-delivered and two delivered-status records |
| Products | 32,951 | 610 missing product-category and description attributes |
| Sellers | 3,095 | No missing values in supplied columns |
| Category translation | 71 | No missing values in supplied columns |

## Findings and treatment

### Geolocation duplication

The geolocation table contains 1,000,163 rows for 19,015 postal-code prefixes, including 261,831 exact duplicate rows. A physical customer-to-geolocation join on postal prefix would produce approximately 15.1 million rows.

**Treatment:** remove exact duplicates, group by postal-code prefix, select representative coordinates, and retain a single canonical city/state label. Do not connect the raw geolocation table directly to customers or sellers.

### Review multiplicity

There are 551 review rows beyond the number of distinct reviewed orders. Some orders contain multiple different scores.

**Treatment:** preserve raw reviews for traceability, but create a deterministic one-review-per-order transformation for executive KPIs. This project uses the latest answered review.

### Customer identity

The customer table contains 99,441 `customer_id` values but 96,096 `customer_unique_id` values. The same real customer receives a different `customer_id` for different orders.

**Treatment:** calculate repeat behavior and monetary segmentation with `customer_unique_id`.

### Multiple facts at different grains

Order items, payments, and reviews are all one-to-many relative to orders. Joining their raw rows into a single wide table can multiply values.

**Treatment:** preserve each native fact grain, aggregate only for a defined metric, and use distinct-order measures for executive counts.

### Count-versus-rate bias

São Paulo produces the most negative orders because it is the largest market, but its one-star rate is lower than the national baseline under a consistent order-level rule. Rio de Janeiro has both meaningful scale and an elevated rate.

**Treatment:** compare volume and rate together, use minimum sample-size thresholds, and avoid writing “concentrated” when a chart shows only counts.

### Unsupported operational labels

The data has no carrier identifier and no observed churn outcome.

**Treatment:** keep recommendations at seller, route, product, delivery, and customer-value level. Label M-score as monetary segmentation rather than churn probability.

## Automated checks

Run:

```bash
python scripts/validate_data.py data/raw
```

The validation script reports schema drift, duplicate keys, orphan relationships, nulls, review conflicts, data coverage, and geolocation expansion risk.
