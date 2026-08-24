# Brazilian Retail Logistics & Customer Sentiment

A Power BI portfolio project exploring how delivery performance relates to customer reviews in the Brazilian Olist marketplace. The project focuses on reproducible metric definitions, honest interpretation of operational risk, and an executive-friendly dashboard.

![Dashboard overview](assets/dashboard-overview.png)

## Business questions

- How strongly are delivery delays associated with negative reviews?
- Which states combine meaningful order volume with elevated customer risk?
- Which product categories contribute the most negative experiences after accounting for scale?
- How should high-value customer segments be monitored without overstating churn?

## Key findings

- Late delivery is associated with substantially worse customer feedback, but the relationship should be described as an association rather than proof of causation.
- Using one review per order and defining negative feedback as a score of 1 or 2, late reviewed orders have an approximately 54% negative rate versus approximately 9% for on-time reviewed orders.
- Rio de Janeiro combines high order volume with an above-average negative-review rate. São Paulo contributes many negative orders largely because it is the largest market; its rate is lower than the national baseline under the same definition.
- Product-category counts should be paired with rates. Ranking only by negative-order count systematically favors high-volume categories.
- The source data has no carrier identifier and no observed churn label. Recommendations are therefore limited to seller, route, product, delivery, and customer-value analysis.

## Dashboard design

The current executive page contains:

- an M-score customer segment selector;
- order and negative-rate KPIs;
- a delay-bin sentiment distribution;
- a geographic sentiment view; and
- a negative-experience category ranking.

The next design iteration is documented in [Productionization roadmap](docs/productionization-roadmap.md). It replaces raw-count comparisons with rate-and-volume views, adds explicit metric definitions, and separates descriptive evidence from operational recommendations.

## Reproducible metric baseline

The following reference values use these rules:

1. Remove exact duplicate review rows.
2. Keep the latest answered review for each order.
3. Define negative feedback as review score `<= 2`.
4. Define late delivery as actual delivery timestamp later than the estimated delivery timestamp.

| Metric | Reference value |
|---|---:|
| Orders | 99,441 |
| Delivered orders | 96,478 |
| Orders with an actual delivery timestamp | 96,476 |
| Reviewed orders | 98,673 |
| Negative reviewed orders | 14,494 |
| Negative-review rate | 14.69% |
| Negative rate among late reviewed orders | 54.06% |
| Negative rate among on-time reviewed orders | 9.23% |
| Estimated excess negative orders associated with lateness | 3,435 |

These are validation targets, not claims that late delivery alone caused every excess negative review. See the complete [metric dictionary](docs/metric-dictionary.md).

## Data model

The portfolio version recommends an order-grain fact table for executive measures, with separate item, payment, and review facts where their native grain is required.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_ORDERS : purchase_date
    DIM_CUSTOMER ||--o{ FACT_ORDERS : customer_unique_id
    DIM_CUSTOMER_GEO ||--o{ FACT_ORDERS : delivery_zip
    FACT_ORDERS ||--o{ FACT_ORDER_ITEMS : order_id
    DIM_PRODUCT ||--o{ FACT_ORDER_ITEMS : product_id
    DIM_SELLER ||--o{ FACT_ORDER_ITEMS : seller_id
    DIM_SELLER_GEO ||--o{ DIM_SELLER : seller_zip
```

Modeling decisions and relationship details are in [Data model](docs/data-model.md).

## Repository contents

```text
assets/     Dashboard preview
data/       Source-data download and placement instructions
docs/       Metric, model, quality, and roadmap documentation
powerbi/    Extracted source-controlled Power BI report definition
scripts/    Data validation checks
```

The supplied PBIX is a thin report connected to a private Power BI Service semantic model. It does not contain a local `DataModel`. The private-workspace-linked PBIX is intentionally excluded from the public repository; its source-controlled report definition is included under `powerbi/report-definition/`. See [Power BI artifact notes](powerbi/README.md).

## Run locally

1. Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
2. Place the nine CSV files in `data/raw/` as described in [data/README.md](data/README.md).
3. Create a Python environment and install the validation dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Validate the source files:

   ```bash
   python scripts/validate_data.py data/raw
   ```

5. In Power BI Desktop, connect a portable semantic model to the validated files and apply the definitions in `docs/metric-dictionary.md`.

## Data quality decisions

The analysis explicitly handles:

- duplicate geolocation records and non-unique postal-code coordinates;
- multiple reviews for the same order;
- one-to-many order-item and order-payment relationships;
- missing product categories and physical attributes;
- the difference between `customer_id` and `customer_unique_id`; and
- count-versus-rate bias in geographic and category comparisons.

See [Data quality findings](docs/data-quality-findings.md) for the observed counts and the recommended treatment.

## Limitations

- The data covers September 2016 through October 2018 and is not a current operational feed.
- The public dataset does not identify freight carriers.
- Customer churn is not directly observed.
- A review score can be associated with an order containing multiple products and sellers, so category-level attribution is not necessarily causal.
- This repository includes the report definition, documentation, and validation code, but not the private Power BI Service semantic model.

## Tools

Power BI, Power Query, DAX, Python, pandas, Git, and GitHub.

## Data attribution

The source data is the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), published under CC BY-NC-SA 4.0. Raw data is not redistributed in this repository.

## License

Code and original documentation in this repository are available under the [MIT License](LICENSE). The Olist dataset remains subject to its own CC BY-NC-SA 4.0 license.
