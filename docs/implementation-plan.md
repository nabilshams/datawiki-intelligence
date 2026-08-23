# DataWiki Intelligence implementation plan

## Delivery approach

The repository is implemented as one FastAPI application with deterministic service boundaries and replaceable adapters. Local development uses only synthetic wiki and Fabric responses. Azure, Fabric, Power BI, repository, Foundry, and Copilot Studio identifiers remain configuration values.

## Phases and executable gates

1. **Foundation**: configuration, contracts, API, correlation middleware, structured logging, mock adapters, health endpoints, ACR remote packaging, initial Bicep, and unit tests. Gate: lint, type check, focused API tests, Bicep build, and an ACR build when an Azure development environment is configured.
2. **Wiki ingestion and retrieval**: customer-defined Markdown organization, optional structured
  YAML metadata, provider abstraction, GitHub and Bitbucket providers, Markdown sections and
  links, commit/checksum change detection, local index, citations, dead-letter recovery, and
  retrieval tests. Gate: fixture validation, zero broken internal links, incremental-ingestion
  tests, and citation evaluations.
3. **Fabric foundation**: Fabric Data Agent contract, identity-aware production adapter, synthetic adapter, semantic-result normalization, source/measure policy, Fabric assets, and validation tests. Gate: source, measure, time, authorization, and empty-result tests.
4. **Foundry orchestration**: one `datawiki-orchestrator`, modular tools, explicit routing, source-separated evidence, prompt-injection controls, and evaluation runner. Gate: routing, safety, and structured-response evaluations.
5. **Visualization**: approved-report resolution, deterministic renderer, validated chart contract, PNG/CSV delivery, alt text, and table fallback. Gate: chart correctness and failure-path tests.
6. **Copilot Studio and Teams**: orchestrator assets, non-overlapping tool descriptions, Adaptive Cards, feedback, channel guidance, and end-to-end checklist. Gate: contract and card-schema tests.
7. **Production hardening**: Entra authentication, managed identity, authorization policies, OpenTelemetry, dashboards, alerts, threat mitigations, CI/CD gates, load harness, and recovery guides. Gate: security, infrastructure, smoke, and reduced evaluation suites.

## Architectural boundaries

- Contracts do not depend on cloud SDK types.
- Repository origin is hidden behind `RepositoryProvider`.
- Analytical execution is hidden behind a Fabric adapter and must return approved source and measure metadata.
- Deterministic code owns authorization, validation, citations, downloads, and chart safety.
- The orchestrator may synthesize evidence but cannot grant access, invent a metric, or execute arbitrary code.
- Specialist agents are deferred until measured evaluations show a benefit.

## Definition of the initial working implementation

The local API starts without Azure credentials, health and readiness endpoints respond, synthetic wiki/Fabric/combined requests return source-separated evidence, ambiguous requests ask for clarification, unsafe requests are rejected, and every response carries a correlation ID. Subsequent phases replace mock adapters without changing API contracts.

## Implementation status

- Phase 1: complete and locally validated.
- Phase 2: complete and locally validated with a generated customer-style fixture containing 28
  searchable knowledge pages, six explicitly labeled navigation pages, one change log, and 112
  parsed sections. The 12-case retrieval evaluation has top-1 source accuracy of `1.0`.
  Production scheduling/webhooks remain gated on Phase 7 Entra token validation.
- Phase 3: synthetic Fabric execution handoff complete and locally validated. Fabric tenant
  execution, semantic-model creation, Data Agent publication, permission checks, and live
  acceptance evidence remain pending an authorized Fabric executor.
