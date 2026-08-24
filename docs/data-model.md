# Data model

## Recommended model

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_ORDERS : purchase_date
    DIM_CUSTOMER ||--o{ FACT_ORDERS : customer_unique_id
    DIM_CUSTOMER_GEO ||--o{ FACT_ORDERS : delivery_zip
    FACT_ORDERS ||--o{ FACT_ORDER_ITEMS : order_id
    FACT_ORDERS ||--o{ FACT_PAYMENTS : order_id
    FACT_ORDERS ||--o{ FACT_REVIEWS : order_id
    DIM_PRODUCT ||--o{ FACT_ORDER_ITEMS : product_id
    DIM_SELLER ||--o{ FACT_ORDER_ITEMS : seller_id
    DIM_SELLER_GEO ||--o{ DIM_SELLER : seller_zip
```

## Table roles

### FactOrders

One row per order. Holds status, customer identity, purchase and delivery timestamps, delivery location, derived delay fields, and the selected order-level review used by executive KPIs.

### FactOrderItems

One row per `order_id` and `order_item_id`. Holds product, seller, item price, freight value, and the shipping-limit timestamp. Category analysis counts distinct orders unless the question explicitly concerns item units.

### FactPayments

One row per payment sequence. Payment totals must be aggregated at order grain before they are combined with item-level values.

### FactReviews

Retains the original review records for traceability. The executive review-selection rule is implemented in a separate order-level transformation.

### DimCustomer

One row per `customer_unique_id`. The source `customer_id` is order-scoped and is retained only as an order relationship key.

### Geography dimensions

Customer and seller geography use separate role-playing dimensions. Each postal-code prefix is reduced to one representative coordinate to prevent relationship expansion.

## Relationship rules

- Use one-to-many relationships from dimensions to facts.
- Use single-direction filtering by default.
- Avoid direct many-to-many relationships between facts.
- Create a dedicated calendar table and disable automatic date/time tables.
- Keep purchase date as the active relationship. Use inactive relationships and `USERELATIONSHIP` for delivery-date measures when necessary.
- Hide identifiers, sort keys, raw timestamps, and implementation fields from report consumers.

## Supplied report architecture

The supplied PBIX is a thin report connected live to a Power BI Service semantic model. Its report visuals reference prepared gold-layer tables such as `gold_final_report_data`, while the model itself is not embedded in the PBIX. For a fully portable portfolio artifact, export or recreate the semantic model as a PBIP project and parameterize the data source.
