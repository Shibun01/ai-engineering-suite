import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import analysis, ingest, search

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting AI-Powered Code Analysis Platform")
    log.info("Model: %s | Embedding: %s", settings.model_name, settings.embedding_model)
    yield
    log.info("Shutting down")


app = FastAPI(
    title="AI-Powered Code Analysis Platform",
    description=(
        "LLM-assisted code analysis with structured output enforcement, "
        "RAG-based documentation search, and anti-hallucination guardrails."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis.router)
app.include_router(ingest.router)
app.include_router(search.router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "model": settings.model_name}
