# Synthetic semantic model specification

This specification is only for the bundled synthetic test data. It is not a customer business
model and must not be promoted as one.

## Tables

Include these Lakehouse tables:

- `dim_customer`: 300 synthetic customer accounts with segment, industry, geography, channel,
  signup date, discount, and account-team attributes.
- `dim_plan`: four synthetic subscription plans and list-price attributes.
- `dim_reporting_period`: 19 closed months from January 2025 through July 2026.
- `fact_subscription_snapshot`: monthly subscription status, recurring revenue, seats, and tenure.
- `fact_subscription_event`: activation, trial, cancellation, suspension, resumption, reactivation,
  and upgrade events.
- `fact_product_usage`: monthly active users, sessions, API calls, and storage consumption.
- `fact_support_case`: resolved synthetic support cases with severity, category, resolution time,
  and satisfaction score.

Hide technical keys from report view except where they are required for relationships.

## Relationships

Create these single-direction, many-to-one relationships:

| From | To | Cardinality | Active |
| --- | --- | --- | --- |
| `fact_subscription_snapshot[customer_key]` | `dim_customer[customer_key]` | Many to one | Yes |
| `fact_subscription_snapshot[period_key]` | `dim_reporting_period[period_key]` | Many to one | Yes |
| `fact_subscription_snapshot[plan_key]` | `dim_plan[plan_key]` | Many to one | Yes |
| `fact_subscription_event[customer_key]` | `dim_customer[customer_key]` | Many to one | Yes |
| `fact_subscription_event[period_key]` | `dim_reporting_period[period_key]` | Many to one | Yes |
| `fact_subscription_event[plan_key]` | `dim_plan[plan_key]` | Many to one | Yes |
| `fact_product_usage[customer_key]` | `dim_customer[customer_key]` | Many to one | Yes |
| `fact_product_usage[period_key]` | `dim_reporting_period[period_key]` | Many to one | Yes |
| `fact_product_usage[plan_key]` | `dim_plan[plan_key]` | Many to one | Yes |
| `fact_support_case[customer_key]` | `dim_customer[customer_key]` | Many to one | Yes |
| `fact_support_case[period_key]` | `dim_reporting_period[period_key]` | Many to one | Yes |

Do not relate tables using names, labels, or dates.

## Approved measures

Create these explicit measures. Do not enable implicit aggregations for fact columns.

### Subscription snapshot measures

```dax
Active Subscribers =
CALCULATE(
    DISTINCTCOUNT(fact_subscription_snapshot[customer_key]),
    KEEPFILTERS(fact_subscription_snapshot[subscription_status] = "Enabled")
)

Trial Subscribers =
CALCULATE(
    DISTINCTCOUNT(fact_subscription_snapshot[customer_key]),
    KEEPFILTERS(fact_subscription_snapshot[subscription_status] = "Trial")
)

Monthly Recurring Revenue =
CALCULATE(
    SUM(fact_subscription_snapshot[monthly_recurring_revenue]),
    KEEPFILTERS(fact_subscription_snapshot[subscription_status] = "Enabled")
)

Annual Recurring Revenue = [Monthly Recurring Revenue] * 12

Active Seats =
CALCULATE(
    SUM(fact_subscription_snapshot[purchased_seats]),
    KEEPFILTERS(fact_subscription_snapshot[subscription_status] = "Enabled")
)

Average Revenue per Active Subscriber =
DIVIDE([Monthly Recurring Revenue], [Active Subscribers])
```

### Lifecycle-event measures

```dax
New Subscribers =
CALCULATE(
    DISTINCTCOUNT(fact_subscription_event[customer_key]),
    KEEPFILTERS(
        fact_subscription_event[event_type] IN {"Activated", "Reactivated"}
    )
)

Churned Subscribers =
CALCULATE(
    DISTINCTCOUNT(fact_subscription_event[customer_key]),
    KEEPFILTERS(fact_subscription_event[event_type] = "Cancelled")
)

Net Subscriber Change = [New Subscribers] - [Churned Subscribers]
```

### Product-usage measures

```dax
Monthly Active Users =
CALCULATE(
    SUM(fact_product_usage[monthly_active_users]),
    KEEPFILTERS(fact_product_usage[subscription_status] = "Enabled")
)

Sessions =
CALCULATE(
    SUM(fact_product_usage[sessions]),
    KEEPFILTERS(fact_product_usage[subscription_status] = "Enabled")
)

API Calls =
CALCULATE(
    SUM(fact_product_usage[api_calls]),
    KEEPFILTERS(fact_product_usage[subscription_status] = "Enabled")
)

Storage GB =
CALCULATE(
    SUM(fact_product_usage[storage_gb]),
    KEEPFILTERS(fact_product_usage[subscription_status] = "Enabled")
)

Seat Adoption Rate = DIVIDE([Monthly Active Users], [Active Seats])
```

### Support measures

```dax
Support Cases = DISTINCTCOUNT(fact_support_case[case_key])

Average Resolution Hours = AVERAGE(fact_support_case[resolution_hours])

Average Satisfaction Score = AVERAGE(fact_support_case[satisfaction_score])
```

Use this description for `[Active Subscribers]` verbatim:

> Synthetic count of distinct customer records with an Enabled subscription in the selected
> reporting-period snapshot. This measure is test-only and is not a customer business definition.

Format subscriber, seat, usage, and case counts as whole numbers. Format recurring revenue as
currency, adoption as a percentage with one decimal, and averages with two decimals. Do not create
calculated columns, SQL views, or alternate measures for these metrics.

## Model metadata

Use these descriptions:

| Object | Description |
| --- | --- |
| `dim_customer` | Synthetic customer attributes for DataWiki integration testing. |
| `dim_plan` | Synthetic plan tiers, list prices, and included seats. |
| `dim_reporting_period` | Synthetic closed monthly reporting periods used to filter snapshots. |
| `fact_subscription_snapshot` | One synthetic subscription-state row per customer and reporting period. |
| `fact_subscription_event` | Synthetic subscription lifecycle events; not causal evidence. |
| `fact_product_usage` | Synthetic monthly product-consumption facts for enabled and trial subscriptions. |
| `fact_support_case` | Synthetic resolved support cases and service metrics. |
| `dim_customer[region]` | Synthetic geographic grouping used only for test breakdowns. |
| `dim_customer[segment]` | Synthetic customer segment used only for test breakdowns. |
| `dim_reporting_period[period_label]` | Human-readable month and year for a closed reporting period. |
| `fact_subscription_snapshot[subscription_status]` | Synthetic state: Enabled, Trial, Disabled, or Cancelled. |

## Expected measure results

Use these values only to validate the semantic model after the DAX measure exists:

| Period | Active Subscribers |
| --- | ---: |
| January 2025 | 12 |
| January 2026 | 225 |
| May 2026 | 283 |
| June 2026 | 283 |
| July 2026 | 283 |

For the complete monthly baseline and July breakdowns, use `data/expected-results.json`. Key July
values include MRR `135,607.90`, active seats `25,923`, monthly active users `16,090`, support
cases `31`, average resolution time `15.64` hours, and average satisfaction score `3.03`.
