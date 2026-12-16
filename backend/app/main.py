import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.api.actions import router as actions_router
from app.services.calendar import configured_calendar
from app.services.communication import GeminiWriter
from app.models.actions import Denied
from app.api.qualification import router as qualification_router
from app.core.config import load_local_config, validate_database_url
from app.repositories.postgres import PostgresRepository
from app.repositories.store import MemoryRepository, Repository, Unavailable
from app.services.intake import EventConflict
from app.services.scoring import budget_floors


def configured_repository() -> Repository:
    if "DATABASE_URL" in os.environ:
        url = os.environ["DATABASE_URL"].strip()
        if not url:
            raise RuntimeError("DATABASE_URL cannot be empty")
        validate_database_url(url, os.getenv("LEADPILOT_ENV", "development"))
        return PostgresRepository(url)
    if os.getenv("LEADPILOT_ENV", "development") != "development":
        raise RuntimeError("DATABASE_URL required outside development")
    return MemoryRepository()


def create_app(repo: Repository | None = None) -> FastAPI:
    budget_floors()
    if os.getenv("PROMPT_VERSION", "v2") not in {"v1", "v2"}:
        raise RuntimeError("Unsupported prompt version")
    api = FastAPI(title="LeadPilot AI")
    api.state.repository = repo if repo is not None else configured_repository()
    api.state.calendar = configured_calendar()
    api.state.writer = GeminiWriter()
    api.include_router(actions_router)
    api.include_router(router)
    api.include_router(qualification_router)

    @api.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    @api.exception_handler(RequestValidationError)
    async def invalid(_: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [{"field": e["loc"][:2], "type": e["type"]} for e in exc.errors()]
        return JSONResponse({"detail": errors}, status_code=422)

    @api.exception_handler(Denied)
    async def denied(_: Request, exc: Denied) -> JSONResponse:
        return JSONResponse({"detail":"Action blocked or no longer current"},status_code=409)

    @api.exception_handler(Unavailable)
    async def unavailable(_: Request, exc: Unavailable) -> JSONResponse:
        return JSONResponse({"detail": "Storage unavailable. Retry the same event."}, status_code=503)

    @api.exception_handler(EventConflict)
    async def conflict(_: Request, exc: EventConflict) -> JSONResponse:
        return JSONResponse({"detail": "Event ID already used with different content"}, status_code=409)

    return api


load_local_config()
app = create_app()
