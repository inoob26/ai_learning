from collections.abc import Sequence

import numpy as np
import pytest
from httpx import ASGITransport, AsyncClient

from api.v1.dependencies import (
    get_document_repository,
    get_embedding_model,
    get_llm_client,
)
from main import app
from schemas.search import NearestChunk
from services.document import DocumentService


DEFAULT_NEAREST_LIMIT = 3

class FakeDocumentRepository:
    def add_chunks(self, items: Sequence[tuple[str, np.ndarray]]) -> None:
        self.added_data = items
    
    def find_nearest(
        self,
        embedding: np.ndarray,
        limit: int = DEFAULT_NEAREST_LIMIT,
    ) -> list[NearestChunk]:
        # Why deterministic, monotonically increasing distances: tests can
        # assert order is preserved by the service, and `limit` is honored.
        fake_chunks = [
            NearestChunk(text=f"fake chunk {i}", distance=0.1 * (i + 1))
            for i in range(limit)
        ]
        return fake_chunks


class FakeLLMClient:
    async def complete(self, prompt: str) -> str:
        self.last_prompt = prompt

        return "test response 123"


class FakeEmbeddingModel:
    def encode(self, text_or_list: str | list[str]):
        if isinstance(text_or_list, str):
            return np.zeros(512)
        else:
            return np.zeros((len(text_or_list), 512))


@pytest.fixture
def fake_repository():
    return FakeDocumentRepository()


@pytest.fixture
def fake_llm():
    return FakeLLMClient()


@pytest.fixture
def fake_embedder():
    return FakeEmbeddingModel()


@pytest.fixture
def service(fake_repository, fake_llm, fake_embedder):
    return DocumentService(
        repository=fake_repository,
        llm_client=fake_llm,
        embedding_model=fake_embedder,
    )


@pytest.fixture
def test_app(fake_repository, fake_llm, fake_embedder):
    """FastAPI app with all external collaborators replaced by fakes."""
    
    app.dependency_overrides[get_document_repository] = lambda: fake_repository
    app.dependency_overrides[get_llm_client] = lambda: fake_llm
    app.dependency_overrides[get_embedding_model] = lambda: fake_embedder
    yield app
    app.dependency_overrides.clear()


@pytest.fixture
async def client(test_app):
    # Why ASGITransport: drives the app in-process without binding a port.
    transport = ASGITransport(app=test_app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
