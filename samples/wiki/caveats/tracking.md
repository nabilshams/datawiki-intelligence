---
type: Data Quality Caveat
title: Synthetic Tracking and Interpretation Caveats
description: Shared limitations for the synthetic subscription analytics model.
tags: [caveat, synthetic]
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

# Synthetic Tracking and Interpretation Caveats

## Delayed events

Lifecycle events may arrive up to two synthetic reporting days late. A recently closed reporting
period can therefore change after the initial refresh.

## Snapshot and event differences

Event measures and month-end snapshot movement answer different questions and need not reconcile
within a single period.

## No causal evidence

The fixture supports retrieval and descriptive breakdowns only. It contains no evidence that one
attribute or event caused a metric to change.
