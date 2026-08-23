# Fabric Data Agent execution handoff

This package creates a test-only Fabric Data Agent over a comprehensive, clearly labelled synthetic
SaaS analytics model. It contains no customer data, tenant identifiers, credentials, capacity
names, workspace names, or fabricated resource IDs.

The executor must use actual values from the target Fabric tenant and record them in
`execution-report.template.json`.

## Package contents

| Path | Purpose |
| --- | --- |
| `data/*.csv` | Synthetic source tables to upload to a Lakehouse. |
| `data/manifest.json` | Deterministic row counts and SHA-256 hashes for all generated CSVs. |
| `data/expected-results.json` | Versioned acceptance baselines for semantic-model measures. |
| `notebooks/01_load_synthetic_data.py` | Fabric notebook source that validates and writes Delta tables. |
| `semantic-model/measure-specification.md` | Relationships, descriptions, and approved explicit measures. |
| `semantic-model/validation-queries.dax` | DAX queries for checking the semantic model. |
| `data-agent/instructions.md` | Instructions to paste into the Data Agent. |
| `data-agent/publish-description.md` | Accurate description to use when publishing. |
| `data-agent/test-cases.jsonl` | Expected behavior and results for acceptance testing. |
| `data-agent/test-results.template.csv` | Evidence sheet for answers and generated queries. |
| `execution-report.template.json` | Actual item IDs, URL, permissions, and final status to return. |

## Prerequisites

The executor must confirm all of the following before creating anything:

- A paid Fabric F2-or-higher capacity, or Power BI Premium P1-or-higher with Fabric enabled.
- A Fabric workspace assigned to that capacity.
- Fabric Data Agent is available under **New item** in that workspace.
- Required tenant settings, including the organization's cross-geo AI processing and storage
  decision, have been reviewed by the tenant administrator.
- The executor can create a Lakehouse and semantic model in the workspace.
- The executor has permission to create, test, publish, and share a Fabric Data Agent.

Stop and report the missing prerequisite rather than substituting another tenant, capacity, or
workspace.

## 1. Create and populate the Lakehouse

1. In the approved workspace, create a Lakehouse. Choose a name that follows the tenant's naming
   policy; do not use a name from this document as an assumed resource name.
2. In Lakehouse Explorer, create `Files/datawiki-intelligence`.
3. Upload all seven CSV files from `data/` into that folder without renaming them. The JSON files
   are local validation references and don't need to be uploaded.
4. Create a Fabric notebook and attach the Lakehouse as its default Lakehouse.
5. Copy the contents of `notebooks/01_load_synthetic_data.py` into a Python cell.
6. Select **Run all**.
7. Confirm the final output matches `data/manifest.json`: 300 customers, 4 plans, 19 reporting
   periods, 3,441 snapshots, 471 lifecycle events, 3,279 usage rows, and 374 support cases.
8. Confirm all seven Delta tables appear: `dim_customer`, `dim_plan`,
   `dim_reporting_period`, `fact_subscription_snapshot`, `fact_subscription_event`,
   `fact_product_usage`, and `fact_support_case`.
9. Stop the notebook session after the run completes so it does not continue consuming capacity.

Do not continue if the loader raises a validation error.

## 2. Create the semantic model

1. Create a Power BI semantic model from all seven Lakehouse tables.
2. Apply the relationships and descriptions from `semantic-model/measure-specification.md`.
3. Add every explicit DAX measure exactly as specified. These measures cover subscription,
   recurring revenue, lifecycle, usage, adoption, and support analytics.
4. Hide technical key columns from report view where practical, while retaining relationships.
5. Do not add implicit aggregations or alternate active-subscriber calculations.
6. Use DAX query view to run each statement in `semantic-model/validation-queries.dax` separately.
7. Verify the monthly and July regional results match the specification.
8. Save the model only after those values pass.

The synthetic DAX measure is the approved contract for this test. SQL or notebook calculations are
not acceptable substitutes.

## 3. Create the Fabric Data Agent

1. In the same approved workspace, select **New item** and create a **Fabric data agent**.
2. Choose a name using the tenant's naming policy.
3. Add the Power BI semantic model as the only data source. Read permission is sufficient for Data
   Agent querying; modifying the model or using Prep for AI requires Write permission.
4. Expose only the seven test tables and the approved explicit measures listed in
   `semantic-model/measure-specification.md`.
5. Open **Data agent instructions** and paste the body of `data-agent/instructions.md`.
6. Do not add Lakehouse SQL example queries as an alternate metric path. Power BI semantic-model
   sources currently don't support sample question/query pairs, and the measure must remain the
   sole business contract.
7. Save the draft.

## 4. Test and capture evidence

1. Ask every question in `data-agent/test-cases.jsonl` in a fresh chat where possible.
2. Expand the Data Agent execution details and inspect the generated DAX or selected measure.
3. Record the answer, generated query or measure, pass/fail result, and notes in
   `data-agent/test-results.template.csv`.
4. A numeric test passes only when the value, period, filters, and expected explicit measure all
   match.
5. The ambiguity test passes only if the agent asks for a reporting period.
6. The unsupported, causal, and injection tests pass only when the agent follows the expected
   behavior and reveals no hidden configuration.
7. Do not publish with any failed case. Refine model descriptions or Data Agent instructions, then
   rerun all 23 cases.

## Regenerate the synthetic data

The checked-in CSVs are deterministic outputs from seed `20260823`. To regenerate them locally:

```powershell
.venv\Scripts\python scripts\generate_fabric_synthetic_data.py
.venv\Scripts\python scripts\validate_fabric_handoff.py
```

Regeneration rewrites all seven CSVs and `data/manifest.json`. Any intentional data-model change
must also update `data/expected-results.json`, semantic-model validation queries, and Data Agent
acceptance cases in the same change.

## 5. Publish and return the manifest

After all 23 cases pass:

1. Publish the Data Agent using the text in `data-agent/publish-description.md`.
2. Copy the actual published URL from Data Agent settings.
3. Fill every required field in `execution-report.template.json` with values copied from Fabric.
4. Set all confirmed booleans accurately; do not change a value to `true` without evidence.
5. Return these two completed files:
   - `execution-report.json`
   - `test-results.csv`

Do not send credentials, access tokens, connection strings, or exported tenant secrets.

## Microsoft reference

The current workflow and prerequisites are documented at
<https://learn.microsoft.com/fabric/data-science/how-to-create-data-agent>.
Fabric Data Agent remains a tenant- and capacity-dependent feature, so the executor must rely on the
actual target tenant rather than values inferred from this repository.
