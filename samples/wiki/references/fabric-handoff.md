---
type: Reference
title: Synthetic Fabric Execution Handoff
description: Repository assets that generate and validate the synthetic Fabric model.
tags: [fabric, provenance, synthetic]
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

# Synthetic Fabric Execution Handoff

## Authoritative repository assets

- `fabric/handoff/data/manifest.json` records CSV row counts and SHA-256 hashes.
- `fabric/handoff/data/expected-results.json` records deterministic metric baselines.
- `fabric/handoff/semantic-model/measure-specification.md` defines approved Power BI measures and
    relationships.
- `scripts/validate_fabric_handoff.py` validates the source package deterministically.
