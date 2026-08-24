# Metric dictionary

This document defines the reference portfolio metrics. The supplied thin PBIX connects to a remote semantic model whose transformations are not embedded, so these definitions are the auditable target for a portable rebuild.

## Grain and review rule

- Executive KPIs use one row per `order_id`.
- Exact duplicate review rows are removed.
- If an order has multiple remaining reviews, keep the record with the latest `review_answer_timestamp`; use `review_creation_date` and `review_id` as deterministic tie-breakers.
- Item and category visuals retain the native order-item grain, while order-level measures use distinct orders.

## Core metrics

| Metric | Definition | Denominator / notes |
|---|---|---|
| Orders | Distinct `order_id` | All statuses unless a visual states otherwise |
| Delivered orders | Distinct orders where `order_status = delivered` | Includes two delivered-status rows without an actual delivery timestamp |
| Reviewed orders | Distinct orders with a selected review score | Excludes orders without a review |
| Delay days | `(actual delivery timestamp - estimated delivery timestamp)` in fractional days | Null when either timestamp is missing |
| Late order | `Delay days > 0` | Requires an actual and estimated delivery timestamp |
| Late rate | Late orders / delivered orders with comparable timestamps | State denominator explicitly in the visual tooltip |
| Negative order | Selected review score is 1 or 2 | Score 3 is neutral; 4 or 5 is positive |
| Negative-review rate | Negative reviewed orders / reviewed orders | Never divide by all orders |
| Late negative rate | Negative late reviewed orders / late reviewed orders | Used to quantify customer risk under lateness |
| On-time negative rate | Negative on-time reviewed orders / on-time reviewed orders | Reference baseline |
| Excess negative orders associated with lateness | `Late reviewed orders * max(0, late negative rate - on-time negative rate)` | Descriptive association, not causal attribution |
| Monetary value | Sum of `payment_value` per `customer_unique_id` | Document whether canceled and unavailable orders are excluded |
| M-score | Equal-count monetary quintile, M5 highest and M1 lowest | Use `customer_unique_id`, never order-scoped `customer_id` |

## Recommended DAX

```DAX
Orders =
DISTINCTCOUNT(FactOrders[order_id])
```

```DAX
Delivered Orders =
CALCULATE(
    [Orders],
    FactOrders[order_status] = "delivered"
)
```

```DAX
Reviewed Orders =
CALCULATE(
    [Orders],
    NOT ISBLANK(FactOrders[ReviewScore])
)
```

```DAX
Late Orders =
CALCULATE(
    [Orders],
    FactOrders[IsLate] = TRUE()
)
```

```DAX
Negative Orders =
CALCULATE(
    [Orders],
    NOT ISBLANK(FactOrders[ReviewScore]),
    FactOrders[ReviewScore] <= 2
)
```

```DAX
Negative Rate =
DIVIDE([Negative Orders], [Reviewed Orders])
```

```DAX
Late Negative Rate =
DIVIDE(
    CALCULATE([Negative Orders], FactOrders[IsLate] = TRUE()),
    CALCULATE([Reviewed Orders], FactOrders[IsLate] = TRUE())
)
```

```DAX
On-time Negative Rate =
CALCULATE(
    [Negative Rate],
    FactOrders[IsLate] = FALSE()
)
```

```DAX
Excess Negative Orders =
VAR RateDifference = [Late Negative Rate] - [On-time Negative Rate]
RETURN
    MAX(0, CALCULATE([Reviewed Orders], FactOrders[IsLate] = TRUE()) * RateDifference)
```

## Interpretation guardrails

- Use “associated with” rather than “caused by” for observational comparisons.
- Always show a rate and a volume together when ranking states or categories.
- Do not recommend carrier-level action because the source data has no carrier identifier.
- Do not call M-score “churn risk”; churn is not observed.
