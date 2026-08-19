import time
import uuid
from typing import Awaitable, Callable

from fastapi import Request, Response
import structlog
from structlog.contextvars import bind_contextvars, clear_contextvars

logger = structlog.get_logger(__name__)


async def correlation_id_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Middleware to inject correlation IDs and log requests."""
    clear_contextvars()
    
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    request_id = str(uuid.uuid4())
    
    bind_contextvars(
        correlation_id=correlation_id,
        request_id=request_id,
        client_host=request.client.host if request.client else None,
        path=request.url.path,
        method=request.method,
    )
    
    start_time = time.perf_counter()
    
    try:
        response = await call_next(request)
        process_time = time.perf_counter() - start_time
        
        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Request-ID"] = request_id
        
        # Don't log health/readiness endpoints at INFO to reduce noise
        if request.url.path not in ["/api/v1/health", "/api/v1/readiness"]:
            logger.info(
                "Request completed", 
                status_code=response.status_code, 
                duration_ms=round(process_time * 1000, 2)
            )
            
        return response
    except Exception as e:
        process_time = time.perf_counter() - start_time
        logger.exception(
            "Request failed", 
            error=str(e), 
            duration_ms=round(process_time * 1000, 2)
        )
        raise
