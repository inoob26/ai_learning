import io

from fastapi import UploadFile
import numpy as np
import pytest

from services.document import PROMPT_TEMPLATE
from schemas.search import SearchResponse
from schemas.document import DocumentUploadResponse

def test_md_splitter_single_section_without_subsections(service):
    md = "## Только один заголовок\n\nКакой-то текст."
    chunks = service.md_splitter(md)
    assert len(chunks) == 1
    assert "Только один заголовок" in chunks[0]


def test_md_splitter_inherits_parent_header(service):
    md = "## Title1\n\n### text1\n\ntext text\n\n### text2\n\ntext2 text2"
    chunks = service.md_splitter(md)
    assert len(chunks) == 2
    assert chunks == ['## Title1\n### text1\n\ntext text', '## Title1\n### text2\n\ntext2 text2']


@pytest.mark.asyncio
async def test_upload_document_stores_all_chunks(service, fake_embedder):
    md_bytes = "## Title1\n\n### text1\n\ntext text\n\n### text2\n\ntext2 text2".encode("utf-8")
    upload = UploadFile(file=io.BytesIO(md_bytes), filename="test.md")
    expected_resp = DocumentUploadResponse(uploaded_chunks=2)

    chunks = ['## Title1\n### text1\n\ntext text', '## Title1\n### text2\n\ntext2 text2']
    passages = [f"passage: {chunk}" for chunk in chunks]
    embeddings = fake_embedder.encode(passages)

    res = await service.upload_document(upload)

    actual_pairs = service.repository.added_data
    assert [text for text, _ in actual_pairs] == chunks
    assert np.array_equal(
        np.array([emb for _, emb in actual_pairs]),
        embeddings,
    )

    assert res == expected_resp


@pytest.mark.asyncio
async def test_search_puts_retrieved_context_into_prompt(service, fake_repository):
    sources = fake_repository.find_nearest(np.ndarray(shape=(2,2)))
    expected_res = SearchResponse(answer="test response 123", sources=sources)

    doc = "\n\n---\n\n".join(source.text for source in sources)
    expected_prompt = PROMPT_TEMPLATE.format(doc=doc, search="вопрос")
    
    res = await service.search("вопрос")
    assert expected_prompt == service.llm_client.last_prompt
    assert expected_res == res
