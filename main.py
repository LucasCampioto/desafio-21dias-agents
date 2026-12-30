import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)


def _load_routes(app: FastAPI) -> None:
    try:
        from routes import chat, evolution, internal, objectives, reminders

        app.include_router(chat.router)
        app.include_router(evolution.router)
        app.include_router(internal.router)
        app.include_router(objectives.router)
        app.include_router(reminders.router)
        app.state.routes_loaded = True
        app.state.routes_error = None
        logger.info("Agent routes loaded")
    except Exception as exc:
        app.state.routes_loaded = False
        app.state.routes_error = str(exc)
        logger.exception("Failed to load agent routes: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not getattr(app.state, "routes_loaded", False):
        _load_routes(app)
    yield


app = FastAPI(title="Quantum Journal Agents", version="0.1.0", lifespan=lifespan)
_load_routes(app)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "quantum-journal-agents"}


@app.get("/health/deep")
async def health_deep():
    result = {
        "status": "ok",
        "routes_loaded": getattr(app.state, "routes_loaded", None),
        "has_openai_key": bool(__import__("os").getenv("OPENAI_API_KEY")),
        "has_mongo_uri": bool(__import__("os").getenv("MONGODB_URI")),
        "mongo_is_localhost": "localhost" in (__import__("os").getenv("MONGODB_URI") or "localhost"),
        "has_agents_api_key": bool(__import__("os").getenv("AGENTS_API_KEY")),
    }

    if getattr(app.state, "routes_error", None):
        result["routes_error"] = app.state.routes_error
        result["status"] = "degraded"

    try:
        import openai

        result["openai"] = "ok"
        result["openai_version"] = getattr(openai, "__version__", "unknown")
    except Exception as exc:
        result["status"] = "degraded"
        result["openai"] = "error"
        result["openai_error"] = str(exc)

    try:
        from db.mongo import get_client

        get_client().admin.command("ping")
        result["mongo"] = "ok"
    except Exception as exc:
        result["status"] = "degraded"
        result["mongo"] = "error"
        result["mongo_error"] = str(exc)

    return result
