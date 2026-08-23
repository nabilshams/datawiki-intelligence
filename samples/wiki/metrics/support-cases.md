---
type: Metric
title: Support Cases
description: Distinct synthetic support cases opened in the selected reporting period.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Support Cases

## Definition

Distinct synthetic support cases opened in the selected reporting period.

## Approved semantic measure

Use only `[Support Cases]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_support_case](/tables/fact_support_case.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

The fixture contains resolved cases only. Also review the [shared tracking caveats](/caveats/tracking.md).
