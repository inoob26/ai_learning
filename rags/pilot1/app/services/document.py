import asyncio
import logging

from fastapi import UploadFile
from sentence_transformers import SentenceTransformer

from repository.document import DocumentRepository
from schemas.document import DocumentUploadResponse
from schemas.search import SearchResponse
from services.llm import LLMClient

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE = (
    "Контекст: {doc}.\n"
    "Вопрос: {search}.\n"
    "Ответь на вопрос используя только информацию из контекста. "
    "Если не знаешь ответа, то напиши нет данных по вашему запросу."
)


class DocumentService:
    """Business logic for ingesting and querying documents."""

    def __init__(
        self,
        repository: DocumentRepository,
        llm_client: LLMClient,
        embedding_model: SentenceTransformer,
    ) -> None:
        self.repository = repository
        self.llm_client = llm_client
        self._embedding_model = embedding_model

    def md_splitter(self, data: str) -> list[str]:
        chunks: list[str] = []
        for i, chunk in enumerate(data.split("\n## ")):
            if i > 0:
                chunk = "## " + chunk

            subsections = chunk.split("\n### ")
            if len(subsections) == 1:
                chunks.append(chunk.strip())
                continue

            parent_header = subsections[0].strip().split("\n")[0]
            for sub in subsections[1:]:
                chunks.append(f"{parent_header}\n### {sub.strip()}")

        return chunks

    async def upload_document(self, file: UploadFile) -> DocumentUploadResponse:
        contents = (await file.read()).decode("utf-8")
        chunks = self.md_splitter(contents)

        # Why batch encode + to_thread: SentenceTransformer.encode is sync and
        # CPU-bound. Running it directly would block the event loop;
        # asyncio.to_thread offloads it. Passing the full list lets the model
        # batch the work internally instead of N model.encode calls.
        passages = [f"passage: {chunk}" for chunk in chunks]
        embeddings = await asyncio.to_thread(self._embedding_model.encode, passages)

        self.repository.add_chunks(list(zip(chunks, embeddings)))
        return DocumentUploadResponse(uploaded_chunks=len(chunks))

    async def search(self, query: str) -> SearchResponse:
        query_embedding = await asyncio.to_thread(
            self._embedding_model.encode, f"query: {query}"
        )
        sources = self.repository.find_nearest(query_embedding)

        doc = "\n\n---\n\n".join(source.text for source in sources)
        prompt = PROMPT_TEMPLATE.format(doc=doc, search=query)

        answer = await self.llm_client.complete(prompt)
        return SearchResponse(answer=answer, sources=sources)
