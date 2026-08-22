# Assumptions

1. Python 3.12 is available for local and CI execution.
2. Customer Azure, Fabric, Power BI, Bitbucket, GitHub, and Copilot Studio identifiers will be supplied per environment; none are inferred.
3. Microsoft Entra ID is the production identity provider. Local mock authentication is permitted only when `DATAWIKI_ENVIRONMENT=local`.
4. End-user identity passthrough will be used where each supported connector preserves it. An API action with an on-behalf-of flow is the fallback.
5. A certified Power BI semantic model is the preferred analytics contract. The mock active-subscriber measure is synthetic and not a customer definition.
6. Bitbucket is initially authoritative and GitHub is a mirror. Configuration can reverse this without changing ingestion contracts.
7. Foundry IQ is preferred when its required capabilities and regional constraints are approved; Azure AI Search is the production fallback.
8. Fabric Data Agent and Fabric IQ availability, licensing, capacity, tenant settings, and cross-product connection status require validation in the target tenant.
9. Private endpoints are a production option because network topology and DNS ownership are not yet known.
10. Generated files are delivered from short-lived, authorized storage links in production; local files are for development only.
