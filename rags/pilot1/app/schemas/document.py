from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """Response returned after successfully ingesting a document."""

    uploaded_chunks: int = Field(
        ...,
        ge=0,
        description="Number of chunks the document was split into and stored.",
    )
