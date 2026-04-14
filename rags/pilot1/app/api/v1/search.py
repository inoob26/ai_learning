from fastapi import APIRouter, Depends
from fastapi import status as api_status

from api.v1.dependencies import get_document_service
from schemas.search import SearchResponse
from services.document import DocumentService

router = APIRouter(prefix="/search", tags=["search"])


@router.get(
    "",
    status_code=api_status.HTTP_200_OK,
    response_model=SearchResponse,
)
async def search(
    query: str,
    service: DocumentService = Depends(get_document_service),
) -> SearchResponse:
    return await service.search(query=query)
