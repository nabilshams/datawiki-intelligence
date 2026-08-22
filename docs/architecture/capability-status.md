# Capability status

Status is intentionally conservative and must be revalidated against the target tenant and current Microsoft documentation before deployment.

| Capability | Status | Initial use | Production fallback |
| --- | --- | --- | --- |
| Power BI semantic models, explicit measures, RLS/OLS | Confirmed | Preferred analytics contract | None; required for governed metrics |
| Fabric Lakehouse, Warehouse, SQL endpoint, KQL/Eventhouse | Confirmed | Approved sources only | Curated source selected by governance |
| Fabric Data Agent | Preview/tenant-dependent integration surface | Adapter and configuration assets | Secured API action over approved semantic/Fabric query path |
| Fabric Data Agent consumed by Foundry | Preview/tenant-dependent | Optional adapter | Copilot Studio direct connection or secured API action |
| Fabric Data Agent connected to Copilot Studio | Preview/tenant-dependent | Preferred when approved | Foundry connection, then secured API action |
| Foundry Agent connected to Copilot Studio | Tenant/channel-dependent | Preferred pro-code bridge | Secured Copilot Studio action to this API |
| Foundry IQ knowledge bases | Availability and feature-dependent | Preferred knowledge adapter | Azure AI Search conventional RAG |
| Azure AI Search vector/hybrid retrieval | Confirmed | Production fallback | Local index is development-only |
| Fabric IQ ontology | Preview/feature-dependent | Deferred pending material-value decision | Semantic model plus curated wiki definitions |
| Advanced model-generated DAX | Preview/high-risk | Not enabled | Approved measures and Fabric Data Agent |
| Foundry Code Interpreter | Feature, policy, and region-dependent | Optional after validation | Deterministic chart renderer |
| Teams Adaptive Cards with image URLs and actions | Confirmed with channel limits | Structured response presentation | Text, table, and secure download links |
| Executable HTML/JavaScript in Teams cards | Unavailable/unsupported by design | Never used | PNG, CSV, text, and approved report links |
| Deprecated Foundry classic agent APIs | Deprecated/prohibited | Never used | Current Foundry SDK and hosted-agent patterns |
| Customer resources and identifiers | Unknown/assumed configuration | Mock adapters locally | Deployment blocked until supplied and validated |

## Preview policy

Preview-dependent paths require an explicit environment approval, documented data-processing and geographic review, reduced blast radius, monitoring, and a tested fallback. Pull requests never deploy preview-dependent integrations to production.
