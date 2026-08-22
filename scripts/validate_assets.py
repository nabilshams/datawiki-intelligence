import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    required = [
        ROOT / "docs/implementation-plan.md",
        ROOT / "docs/architecture/capability-status.md",
        ROOT / "docs/deployment/acr-build.md",
        ROOT / "docs/operations/wiki-ingestion.md",
        ROOT / "docs/operations/wiki-improvement-review.md",
        ROOT / "docs/phase-2-completion.md",
        ROOT / "evaluations/datasets/wiki-retrieval-v1.jsonl",
        ROOT / "evaluations/reports/wiki-retrieval-phase2.json",
        ROOT / "infra/bicep/main.bicep",
        ROOT / "infra/bicep/registry.bicep",
        ROOT / "scripts/build_acr.ps1",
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

    if "az acr build" not in main_workflow:
        raise SystemExit("The main workflow must publish images through an ACR remote build")


if __name__ == "__main__":
    main()
