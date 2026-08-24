# Productionization roadmap

This is a portfolio project, so the roadmap prioritizes analytical credibility and reproducibility over enterprise infrastructure.

## Portfolio-ready scope

- Publish a source-controlled Power BI report definition.
- Make every KPI auditable through a metric dictionary.
- Parameterize source paths and document refresh steps.
- Add automated source-data validation.
- Display data coverage and last-refresh time.
- Pair volume and rate in state and category comparisons.
- Add accessible legends, selected-filter state, reset behavior, tooltips, and drill-through pages.

## Recommended dashboard revision

### Executive overview

- Delivered orders
- Late-delivery rate
- Negative-review rate
- Late-order negative rate
- Excess negative orders associated with lateness
- Delay-bin volume plus negative-rate line
- State risk matrix: volume on X, negative rate on Y, late orders as bubble size

### Geography and route detail

- State risk map using rate as color and volume as bubble size
- Seller-state to customer-state route performance
- Minimum sample-size control
- State drill-through

### Product and customer detail

- Category orders, negative orders, negative rate, and late rate
- Product weight and volume relationship to delivery performance
- M1-M5 customer segment comparison
- Category drill-through

## Enterprise extensions

These are appropriate future enhancements but are not required for the GitHub portfolio version:

- shared cloud data source or lakehouse;
- scheduled incremental refresh;
- development, test, and production deployment stages;
- row-level security;
- refresh and data-quality alerts;
- semantic-model performance monitoring; and
- formal ownership, SLA, and data-catalog registration.
