from pydantic import BaseModel, Field


class NearestChunk(BaseModel):
    """One result row from a vector similarity search."""

    text: str = Field(..., description="The stored chunk text.")
    distance: float = Field(
        ...,
        description="Cosine distance from the query embedding (lower is closer).",
    )


class SearchResponse(BaseModel):
    """Response returned by the RAG search endpoint."""

    answer: str = Field(
        ...,
        description="LLM-generated answer grounded in the retrieved chunks.",
    )
    sources: list[NearestChunk] = Field(
        default_factory=list,
        description="The chunks the answer was grounded in, ordered by distance.",
    )
