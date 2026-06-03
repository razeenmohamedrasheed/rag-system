from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.documents import DocumentUploadResponse, DocumentListResponse, DocumentStatusResponse
from app.api.v1.documents.controller import DocumentController
from app.utils.jwt_token_service import JWTHandler
from app.services.dependancy import get_current_user

router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    is_public: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await DocumentController.upload(
        file=file,
        is_public=is_public,
        user_id=current_user["sub"],
        background_tasks=background_tasks,
        db=db,
    )


@router.get("/", response_model=list[DocumentListResponse], status_code=200)
def get_documents(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DocumentController.get_all(current_user["sub"], db)


@router.get("/{document_id}", response_model=DocumentStatusResponse, status_code=200)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DocumentController.get_by_id(document_id, current_user["sub"], db)


@router.delete("/{document_id}", status_code=200)
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DocumentController.delete(document_id, current_user["sub"], db)