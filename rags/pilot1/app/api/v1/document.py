from fastapi import APIRouter, Depends, UploadFile
from fastapi import status as api_status

from api.v1.dependencies import get_document_service
from schemas.document import DocumentUploadResponse
from services.document import DocumentService

router = APIRouter(prefix="/document", tags=["documents"])


@router.post(
    "",
    status_code=api_status.HTTP_201_CREATED,
    response_model=DocumentUploadResponse,
)
async def upload_document(
    file: UploadFile,
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    return await service.upload_document(file=file)
