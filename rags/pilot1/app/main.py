import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sentence_transformers import SentenceTransformer

from api.v1.document import router as document_router
from api.v1.search import router as search_router
from config import settings
from db import close_pool
from services.llm import LLMError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Why load here, not at import: the embedding model is large and slow to
    # initialize. Doing it in lifespan keeps import side-effects clean,
    # exposes a single instance via app.state for DI, and lets tests swap it.
    logger.info("loading embedding model %s", settings.EMBEDDING_MODEL)
    app.state.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    try:
        yield
    finally:
        close_pool()


app = FastAPI(title="DevOps RAG API", lifespan=lifespan)

app.include_router(document_router)
app.include_router(search_router)


@app.exception_handler(LLMError)
async def llm_error_handler(_: Request, exc: LLMError) -> JSONResponse:
    logger.warning("LLM upstream error: %s", exc)
    return JSONResponse(status_code=502, content={"detail": str(exc)})
