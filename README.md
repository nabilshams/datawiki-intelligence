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

## Remote container build

Docker Desktop is not required. The repository provisions Azure Container Registry and uses
ACR Tasks to build the image on Azure-hosted workers. Supply an existing resource group and an
immutable tag such as a Git commit SHA:

```powershell
.\scripts\build_acr.ps1 `
  -ResourceGroup $env:AZURE_RESOURCE_GROUP `
  -EnvironmentName development `
  -ImageTag (git rev-parse HEAD)
```

The script does not authenticate interactively, create a resource group, or infer a subscription.
It deploys the registry idempotently and prints the fully qualified image reference. See
[ACR build and deployment](docs/deployment/acr-build.md) for permissions and the full sequence.

## Configuration

Copy `.env.example` to `.env` and supply only values for resources that exist in the selected environment. Blank customer-specific values are intentional. Production refuses mock authentication and mock service adapters.

## Repository ingestion

Local mode ingests the clearly labelled synthetic Markdown under `samples/wiki`. For a real
repository, set `DATAWIKI_REPOSITORY_PROVIDER` to `github` or `bitbucket`, provide the HTTPS
authoritative repository URL, branch, path filter, and a short-lived token through the deployment
secret store. The provider origin is validated and the token is redacted by the settings contract.

Reconciliation preserves commit, path, section, repository, source URL, classification, supplied
front matter, and checksums. It detects additions, updates, deletions, renames, duplicate content,
broken internal file/section links, and failed items. See
[wiki ingestion operations](docs/operations/wiki-ingestion.md).

Run the measured synthetic retrieval evaluation with:

```powershell
.venv\Scripts\python evaluations\runners\wiki_retrieval.py
```

The current report covers two synthetic cases only and is not a production quality claim.

## Current scope

The API supports health, readiness, deterministic intent classification, incrementally indexed
wiki answers with exact citations, synthetic Fabric answers, clarification, safety rejection,
correlation IDs, and local ingestion diagnostics. See
[the implementation plan](docs/implementation-plan.md) and
[capability status](docs/architecture/capability-status.md).

All bundled examples are synthetic. The project has no Google BigQuery runtime dependency.
