# Test deployment evidence

- Date: 2026-08-22
- Environment: `test`
- Region: Australia East
- Resource group: `rg-datawiki-intelligence-test`
- GitHub source: `https://github.com/nabilshams/datawiki-intelligence`
- Branch: `main`
- Indexed path: `samples/wiki/**/*.md`
- Indexed commit: `a52af2981a2eefed9fc313397a27a3625c971e9b`
- ACR image tag: `test-20260822105718`
- ACR image digest: `sha256:3da073a3e4d5c8b4747430697164ad7f388f2199313c2bded78f1f2c176c6d3e`
- Container App: `datawiki-test-zbeenh-api`
- Ingress: internal only

## Verification

- Azure deployment provisioning state: `Succeeded`.
- Container App running state: `Running`.
- Active revision health: `Healthy` with one replica.
- Public GitHub requests returned HTTP 200 without a credential.
- Ingestion reported three files, six sections, no duplicate groups, no broken links, and no failed
  items.
- `/health` and `/ready` probes returned HTTP 200.
- A deployed wiki query cited `samples/wiki/metrics/active-subscriber.md`, section `Definition`, at
  the exact indexed commit.
- Container Apps contains no GitHub token environment variable and no secrets.
- Managed identity has `AcrPull` at the ACR scope.
- No Fabric, Foundry, Azure AI Search, or active Key Vault resources are deployed.

This deployment uses synthetic wiki content stored in the public GitHub repository. It is an
internal smoke-test deployment and is not a production endpoint.
