# ADR 0004: Foundry IQ with a prompt agent

- Status: Implemented for test
- Date: 2026-08-22

## Context

The wiki query path does not require an always-on custom API once a managed knowledge layer and
prompt agent satisfy retrieval, citation, safety, and observability requirements. Automation of
GitHub synchronization can be added later; the immediate requirement is a controlled one-time
snapshot.

## Decision

Push the approved GitHub Markdown snapshot into an Azure AI Search semantic index, register that
index as a GA `2026-04-01` Foundry IQ search-index knowledge source and knowledge base, and attach
the knowledge-base MCP endpoint to one Foundry prompt agent named `datawiki-orchestrator`.

The initial knowledge base uses extractive retrieval without its own LLM. The prompt agent uses a
separately deployed `gpt-5-mini` model to synthesize grounded answers. This avoids preview answer
synthesis inside the knowledge base while the Foundry-to-knowledge-base MCP connection remains a
preview-dependent integration that must be evaluated.

## Consequences

- The equivalent agent evaluations passed, so the test Container App, managed environment, ACR,
  runtime identity, storage account, and Application Insights resources are retired. The shared
  Log Analytics workspace remains for Foundry IQ diagnostics.
- The GitHub snapshot is immutable until the one-time setup script is run again intentionally.
- Exact Git commit, path, section, URL, and classification are stored as index fields.
- Public network policy may require private networking before this pattern is production-ready.
- Copilot Studio and Teams integration remain deferred.
