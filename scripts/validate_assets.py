import json
from pathlib import Path

from validate_fabric_handoff import main as validate_fabric_handoff
from validate_synthetic_wiki import main as validate_synthetic_wiki

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    required = [
        ROOT / "docs/implementation-plan.md",
        ROOT / "docs/architecture/capability-status.md",
        ROOT / "docs/deployment/acr-build.md",
        ROOT / "docs/deployment/test-deployment-evidence.md",
        ROOT / "docs/operations/wiki-ingestion.md",
        ROOT / "docs/operations/wiki-improvement-review.md",
        ROOT / "docs/phase-2-completion.md",
        ROOT / "docs/decisions/0005-customer-wiki-knowledge-pattern.md",
        ROOT / "evaluations/datasets/wiki-retrieval-v1.jsonl",
        ROOT / "evaluations/reports/wiki-retrieval-phase2.json",
        ROOT / "agents/foundry-orchestrator/instructions.md",
        ROOT / "evaluations/runners/foundry_agent.py",
        ROOT / "infra/bicep/main.bicep",
        ROOT / "infra/bicep/foundry-iq.bicep",
        ROOT / "infra/bicep/environments/foundry-iq-test.bicepparam",
        ROOT / "infra/bicep/registry.bicep",
        ROOT / "scripts/build_acr.ps1",
        ROOT / "scripts/setup_foundry_iq.py",
        ROOT / "scripts/generate_fabric_synthetic_data.py",
        ROOT / "scripts/generate_synthetic_wiki.py",
        ROOT / "scripts/validate_fabric_handoff.py",
        ROOT / "scripts/validate_synthetic_wiki.py",
        ROOT / "fabric/handoff/README.md",
        ROOT / "fabric/handoff/data/dim_customer.csv",
        ROOT / "fabric/handoff/data/dim_plan.csv",
        ROOT / "fabric/handoff/data/dim_reporting_period.csv",
        ROOT / "fabric/handoff/data/fact_subscription_snapshot.csv",
        ROOT / "fabric/handoff/data/fact_subscription_event.csv",
        ROOT / "fabric/handoff/data/fact_product_usage.csv",
        ROOT / "fabric/handoff/data/fact_support_case.csv",
        ROOT / "fabric/handoff/data/manifest.json",
        ROOT / "fabric/handoff/data/expected-results.json",
        ROOT / "fabric/handoff/notebooks/01_load_synthetic_data.py",
        ROOT / "fabric/handoff/semantic-model/measure-specification.md",
        ROOT / "fabric/handoff/semantic-model/validation-queries.dax",
        ROOT / "fabric/handoff/data-agent/instructions.md",
        ROOT / "fabric/handoff/data-agent/publish-description.md",
        ROOT / "fabric/handoff/data-agent/test-cases.jsonl",
        ROOT / "fabric/handoff/data-agent/test-results.template.csv",
        ROOT / "fabric/handoff/execution-report.template.json",
        ROOT / ".env.example",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit(f"Missing required assets: {json.dumps(missing)}")

    forbidden = ["google-cloud-bigquery", "from google.cloud import bigquery"]
    searchable = list((ROOT / "src").rglob("*.py")) + [ROOT / "pyproject.toml"]
    violations = [
        str(path.relative_to(ROOT))
        for path in searchable
        if any(term in path.read_text(encoding="utf-8").lower() for term in forbidden)
    ]
    if violations:
        raise SystemExit(f"BigQuery runtime dependency found: {json.dumps(violations)}")

    main_workflow = (ROOT / ".github/workflows/main.yml").read_text(encoding="utf-8")
    forbidden_actions = ["docker/setup-buildx-action", "docker/build-push-action"]
    action_violations = [action for action in forbidden_actions if action in main_workflow]
    if action_violations:
        raise SystemExit(f"Local Docker workflow action found: {json.dumps(action_violations)}")

    if "infra/bicep/environments/foundry-iq-test.bicepparam" not in main_workflow:
        raise SystemExit("The main workflow must deploy the Foundry IQ test parameter file")

    retired_runtime_references = ["az acr build", "infra/bicep/main.bicep", "registry.bicep"]
    runtime_violations = [
        reference for reference in retired_runtime_references if reference in main_workflow
    ]
    if runtime_violations:
        raise SystemExit(
            f"Retired container runtime found in main workflow: {json.dumps(runtime_violations)}"
        )

    validate_fabric_handoff()
    validate_synthetic_wiki()


if __name__ == "__main__":
    main()
