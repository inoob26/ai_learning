from fastapi import Depends, Request
from sentence_transformers import SentenceTransformer

from repository.document import DocumentRepository
from services.document import DocumentService
from services.llm import LLMClient


def get_document_repository() -> DocumentRepository:
    return DocumentRepository()


def get_llm_client() -> LLMClient:
    return LLMClient()


def get_embedding_model(request: Request) -> SentenceTransformer:
    # Why pull from app.state: the model is loaded once in the lifespan hook
    # and reused across all requests. Building it per request would take
    # seconds and exhaust memory.
    return request.app.state.embedding_model


def get_document_service(
    repository: DocumentRepository = Depends(get_document_repository),
    llm_client: LLMClient = Depends(get_llm_client),
    embedding_model: SentenceTransformer = Depends(get_embedding_model),
) -> DocumentService:
    return DocumentService(
        repository=repository,
        llm_client=llm_client,
        embedding_model=embedding_model,
    )
