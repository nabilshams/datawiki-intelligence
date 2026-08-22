import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status

from datawiki_intelligence.config import get_settings
from datawiki_intelligence.contracts import (
    HealthResponse,
    IngestionRequest,
    QueryRequest,
    QueryResponse,
)
from datawiki_intelligence.knowledge.factory import create_repository_provider
from datawiki_intelligence.knowledge.index import LocalKnowledgeIndex
from datawiki_intelligence.knowledge.ingestion import KnowledgeIngestionService
from datawiki_intelligence.knowledge.models import IngestionReport
from datawiki_intelligence.knowledge.providers import RepositoryProviderError
from datawiki_intelligence.knowledge.retrieval import KnowledgeRetrievalService
from datawiki_intelligence.observability import (
    configure_logging,
    correlation_id_context,
    correlation_middleware,
)
from datawiki_intelligence.orchestrator import Orchestrator
from datawiki_intelligence.services import SyntheticFabricService

settings = get_settings()
configure_logging(settings.log_level)


def create_app() -> FastAPI:
    index = LocalKnowledgeIndex(Path(settings.knowledge_index_path))
    ingestion = KnowledgeIngestionService(
        create_repository_provider(settings),
        index,
        dead_letter_path=Path(settings.ingestion_dead_letter_path),
    )
    orchestrator = Orchestrator(
        KnowledgeRetrievalService(
            index,
            allowed_classifications=set(settings.allowed_knowledge_classifications),
        ),
        SyntheticFabricService(),
    )

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        try:
            application.state.ingestion_report = await ingestion.ingest()
        except RepositoryProviderError:
            logging.getLogger("datawiki.ingestion").exception("repository_ingestion_failed")
            application.state.ingestion_report = IngestionReport(
                provider=settings.repository_provider,
                commit="",
                failed_items=["repository_snapshot"],
            )
        yield

    application = FastAPI(
        title="DataWiki Intelligence API",
        version="0.2.0",
        description="Grounded enterprise knowledge and governed Fabric analytics.",
        lifespan=lifespan,
    )
    application.middleware("http")(correlation_middleware)

    @application.get("/health", response_model=HealthResponse, tags=["operations"])
    async def health() -> HealthResponse:
        return HealthResponse(status="healthy")

    @application.get("/ready", response_model=HealthResponse, tags=["operations"])
    async def ready() -> HealthResponse:
        if not index.state.commit:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
        return HealthResponse(status="ready")

    @application.post("/v1/query", response_model=QueryResponse, tags=["assistant"])
    async def query(payload: QueryRequest, request: Request) -> QueryResponse:
        correlation_id = correlation_id_context.get() or request.headers.get("x-correlation-id", "")
        return await orchestrator.query(payload, correlation_id)

    @application.get(
        "/v1/ingestion/status",
        response_model=IngestionReport,
        tags=["ingestion"],
    )
    async def ingestion_status(request: Request) -> IngestionReport:
        report: IngestionReport = request.app.state.ingestion_report
        return report

    @application.post(
        "/v1/ingestion/reconcile",
        response_model=IngestionReport,
        tags=["ingestion"],
    )
    async def reconcile(payload: IngestionRequest, request: Request) -> IngestionReport:
        if settings.environment != "local":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="API-triggered ingestion is disabled outside local mode",
            )
        report = await ingestion.ingest(full_rebuild=payload.full_rebuild)
        request.app.state.ingestion_report = report
        return report

    return application


app = create_app()
