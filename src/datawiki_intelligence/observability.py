import logging
import time
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from uuid import uuid4

from fastapi import Request, Response
from pythonjsonlogger.json import JsonFormatter

correlation_id_context: ContextVar[str] = ContextVar("correlation_id", default="")


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logging.basicConfig(level=level.upper(), handlers=[handler], force=True)


async def correlation_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    correlation_id = request.headers.get("x-correlation-id") or str(uuid4())
    token = correlation_id_context.set(correlation_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
        response.headers["x-correlation-id"] = correlation_id
        logging.getLogger("datawiki.request").info(
            "request_completed",
            extra={
                "correlation_id": correlation_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
            },
        )
        return response
    finally:
        correlation_id_context.reset(token)
