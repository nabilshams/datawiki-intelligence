# DataWiki Intelligence

DataWiki Intelligence is an enterprise knowledge and governed analytics assistant for Microsoft Fabric, Power BI, Microsoft Foundry, Copilot Studio, Teams, and Microsoft 365 Copilot. The repository currently provides a locally runnable synthetic foundation while cloud adapters remain configuration-driven.

## Local setup

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m uvicorn datawiki_intelligence.main:app --reload
```

Open `http://localhost:8000/docs`. No Azure credentials are required in local mock mode.

Foundry Agent Inspector tooling currently requires a Starlette version that conflicts with
FastAPI. Install it in a separate environment to keep the API dependency graph reproducible:

```powershell
py -3.12 -m venv .venv-agent
.venv-agent\Scripts\python -m pip install ".[agent-debug]"
```

## Tests

```powershell
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m mypy src
.venv\Scripts\python -m pytest
```

## Foundry IQ test deployment

The deployed test query path uses Foundry IQ and the `datawiki-orchestrator` Foundry prompt agent.
It does not require Docker Desktop, Azure Container Registry, or Azure Container Apps. Deploy the
isolated Foundry account, project, and Azure AI Search service with:

```powershell
az deployment group create `
  --resource-group $env:AZURE_RESOURCE_GROUP `
  --parameters infra/bicep/environments/foundry-iq-test.bicepparam
```

Run the intentional one-time GitHub snapshot ingestion after deployment:

```powershell
.venv\Scripts\python scripts\setup_foundry_iq.py `
  --search-endpoint https://<search-service>.search.windows.net
```

Agent instructions are versioned in
[agents/foundry-orchestrator/instructions.md](agents/foundry-orchestrator/instructions.md). The
legacy container templates remain for deployment-history reference but are not used by active
workflows.

## Configuration

Copy `.env.example` to `.env` and supply only values for resources that exist in the selected environment. Blank customer-specific values are intentional. Production refuses mock authentication and mock service adapters.

## Repository ingestion

DataWiki ingests the customer's existing Markdown wiki as the contextual knowledge layer around
governed data. Plain Markdown is valid; arbitrary YAML frontmatter and normal Markdown links are
preserved when present. No OKF conversion, prescribed taxonomy, or fixed directory structure is
required. Local mode ingests the clearly labelled synthetic customer-style wiki under
`samples/wiki`. For a real repository, set `DATAWIKI_REPOSITORY_PROVIDER` to `github` or
`bitbucket`, provide the HTTPS authoritative repository URL, branch, and path filter. Public GitHub
repositories require no token.
For a private repository, supply a short-lived token through the deployment secret store. The
provider origin is validated and configured tokens are redacted by the settings contract.

Reconciliation preserves commit, path, section, repository, source URL, classification, supplied
front matter, and checksums. It detects additions, updates, deletions, renames, duplicate content,
broken internal file/section links, and failed items. See
[wiki ingestion operations](docs/operations/wiki-ingestion.md).

Generate and validate the synthetic wiki fixture with:

```powershell
.venv\Scripts\python scripts\generate_synthetic_wiki.py
.venv\Scripts\python scripts\validate_synthetic_wiki.py
```

Run the measured synthetic retrieval evaluation with:

```powershell
.venv\Scripts\python evaluations\runners\wiki_retrieval.py
```

The current report covers 12 synthetic customer-wiki retrieval cases and is not a production
quality claim.

Run the Foundry prompt-agent evaluation with:

```powershell
.venv\Scripts\python evaluations\runners\foundry_agent.py `
  --project-endpoint https://<foundry-account>.services.ai.azure.com/api/projects/<project>
```

## Fabric execution handoff

The repository includes a test-only package for an authorized Fabric user to create the synthetic
Lakehouse tables, semantic model, and Fabric Data Agent without receiving customer data or guessed
tenant identifiers. Start with the
[Fabric Data Agent execution handoff](fabric/handoff/README.md).

Validate the package locally with:

```powershell
.venv\Scripts\python scripts\validate_fabric_handoff.py
```

## Current scope

The API supports health, readiness, deterministic intent classification, incrementally indexed
wiki answers with exact citations, synthetic Fabric answers, clarification, safety rejection,
correlation IDs, and local ingestion diagnostics. See
[the implementation plan](docs/implementation-plan.md) and
[capability status](docs/architecture/capability-status.md).

All bundled examples are synthetic. The project has no Google BigQuery runtime dependency.
