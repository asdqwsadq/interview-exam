from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from enterprise_qa.config import DEFAULT_AS_OF_DATE, load_settings
from enterprise_qa.engine import answer
from enterprise_qa.session import reset_session

WEB_ROOT = Path(__file__).resolve().parent
STATIC_DIR = WEB_ROOT / "static"


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    verbose: bool = False
    reset_session: bool = False


class AskResponse(BaseModel):
    text: str
    full_text: str
    sources: list[dict[str, str]]
    blocked: bool
    needs_clarification: bool


class HealthResponse(BaseModel):
    status: str
    as_of_date: str
    db_path: str
    kb_path: str


def create_app() -> FastAPI:
    app = FastAPI(title="Enterprise QA", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        settings = load_settings()
        return HealthResponse(
            status="ok",
            as_of_date=settings.as_of_date.isoformat(),
            db_path=str(settings.db_path),
            kb_path=str(settings.kb_path),
        )

    @app.post("/api/reset-session")
    def api_reset_session() -> dict[str, str]:
        reset_session()
        return {"status": "ok"}

    @app.post("/api/ask", response_model=AskResponse)
    def api_ask(body: AskRequest) -> AskResponse:
        if body.reset_session:
            reset_session()
        result = answer(body.question.strip(), verbose=body.verbose)
        return AskResponse(
            text=result.text,
            full_text=result.full_text,
            sources=[{"kind": s.kind, "ref": s.ref} for s in result.sources],
            blocked=result.blocked,
            needs_clarification=result.needs_clarification,
        )

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    return app


app = create_app()
