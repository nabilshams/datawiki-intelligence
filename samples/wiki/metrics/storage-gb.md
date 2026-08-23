---
type: Metric
title: Storage GB
description: Synthetic storage consumed by Enabled subscriptions in the selected reporting period.
tags: [fabric, metric, synthetic]
status: draft
generated: { by: process:datawiki-okf-generator, at: 2026-08-23T00:00:00Z }
verified: { by: process:validate-assets, at: 2026-08-23T00:00:00Z }
sources:
  - id: fabric-handoff
    resource: /references/fabric-handoff.md
    title: Synthetic Fabric execution handoff
classification: internal
data_classification: synthetic
---

# Storage GB

## Definition

Synthetic storage consumed by Enabled subscriptions in the selected reporting period.

## Approved semantic measure

Use only `[Storage GB]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_product_usage](/tables/fact_product_usage.md) and filtered through the
linked dimensions. Its display format is decimal GB.

## Caveats

The fixture does not model storage retention or billing adjustments. Also review the [shared tracking caveats](/caveats/tracking.md).
