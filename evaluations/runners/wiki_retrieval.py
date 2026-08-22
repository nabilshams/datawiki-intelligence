import asyncio
import json
from pathlib import Path

from datawiki_intelligence.config import Settings
from datawiki_intelligence.knowledge.factory import create_repository_provider
from datawiki_intelligence.knowledge.index import LocalKnowledgeIndex
from datawiki_intelligence.knowledge.ingestion import KnowledgeIngestionService
from datawiki_intelligence.knowledge.retrieval import KnowledgeRetrievalService


async def evaluate(dataset_path: Path) -> dict[str, float | int]:
    settings = Settings(environment="local", auth_mode="mock")
    index = LocalKnowledgeIndex()
    await KnowledgeIngestionService(
        create_repository_provider(settings),
        index,
        dead_letter_path=Path("artifacts/evaluation-dead-letter.jsonl"),
    ).ingest(full_rebuild=True)
    retriever = KnowledgeRetrievalService(index)
    cases = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8").splitlines()]
    correct = 0
    for case in cases:
        results = retriever.search(case["question"])
        if results and results[0].source_path == case["expected_source_path"]:
            correct += 1
    return {"cases": len(cases), "top_1_source_accuracy": correct / len(cases)}


if __name__ == "__main__":
    result = asyncio.run(evaluate(Path("evaluations/datasets/wiki-retrieval-v1.jsonl")))
    print(json.dumps(result, indent=2, sort_keys=True))
