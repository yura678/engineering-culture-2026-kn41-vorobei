"""HTTP-шар сервісу: ендпойнти черги на консультацію."""

import time
import uuid

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import log_event, metrics, request_id_var
from app.reports import router as reports_router
from app.storage import StorageFullError, storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log_event(
    "info",
    "service.start",
    app_name=settings.app_name,
    app_env=settings.app_env,
    version=__version__,
)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(500, duration_ms)
        log_event(
            "error",
            "request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=duration_ms,
            error=type(exc).__name__,
        )
        raise
    finally:
        request_id_var.reset(token)

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    status = response.status_code
    level = "error" if status >= 500 else "warning" if status >= 400 else "info"
    metrics.record(status, duration_ms)
    log_event(
        level,
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, object]:
    """Лічильники запитів і затримка p95 у пам'яті процесу."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    q: str | None = None,
    sort: str = "created_at",
) -> list[Item]:
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    query = (q or "").strip()
    if query:
        needle = query.casefold()
        items = [item for item in items if needle in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    try:
        item = storage.add(payload)
    except StorageFullError as err:
        raise HTTPException(status_code=409, detail=str(err)) from err
    log_event("info", "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
