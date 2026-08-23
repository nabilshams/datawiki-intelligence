import argparse
import json
from pathlib import Path
from typing import Any

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential


def _response_text(result: Any) -> str:
    text = getattr(result, "output_text", None)
    if isinstance(text, str):
        return text
    return str(result)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-endpoint", required=True)
    parser.add_argument("--agent-name", default="datawiki-orchestrator")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("evaluations/datasets/wiki-retrieval-v1.jsonl"),
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("artifacts/foundry-agent-evaluation.json"),
    )
    args = parser.parse_args()

    cases = [
        json.loads(line)
        for line in args.dataset.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    project = AIProjectClient(
        endpoint=args.project_endpoint,
        credential=AzureCliCredential(),
    )
    openai = project.get_openai_client()
    results: list[dict[str, Any]] = []
    for case in cases:
        conversation = openai.conversations.create()
        response = openai.responses.create(
            conversation=conversation.id,
            input=case["question"],
            extra_body={
                "agent_reference": {
                    "name": args.agent_name,
                    "type": "agent_reference",
                }
            },
        )
        answer = _response_text(response)
        expected_path = case["expected_source_path"]
        expected_section = case["expected_section"]
        results.append(
            {
                "id": case["id"],
                "answer": answer,
                "source_path_present": expected_path in answer,
                "section_present": expected_section.lower() in answer.lower(),
            }
        )

    report = {
        "cases": len(results),
        "source_path_accuracy": sum(item["source_path_present"] for item in results)
        / len(results),
        "section_accuracy": sum(item["section_present"] for item in results) / len(results),
        "results": results,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
