import hashlib
import uuid

from fastapi import HTTPException, UploadFile, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.schemas.documents import DocumentUploadResponse, DocumentListResponse, DocumentStatusResponse
from app.database.crud.document_crud import DocumentCRUD
from app.utils.s3_handler import s3_handler
from app.utils.logger import logger

# max file size 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024


class DocumentController:

    @staticmethod
    async def upload(
        file: UploadFile,
        is_public: bool,
        user_id: str,
        background_tasks: BackgroundTasks,
        db: Session,
    ) -> DocumentUploadResponse:

        # validate file type
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )

        # read file bytes
        file_bytes = await file.read()

        # validate file size
        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds 10MB limit"
            )

        # generate md5 hash
        md5_hash = hashlib.md5(file_bytes).hexdigest()

        # check duplicate
        existing = DocumentCRUD.get_by_md5(db, md5_hash)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This file has already been uploaded"
            )

        # generate s3 key
        s3_key = f"documents/{user_id}/{uuid.uuid4()}_{file.filename}"

        # upload to s3
        s3_handler.upload_file(file_bytes, s3_key)

        # save to db
        try:
            document = DocumentCRUD.create(
                db=db,
                user_id=user_id,
                file_name=file.filename,
                s3_key=s3_key,
                file_size=len(file_bytes),
                md5_hash=md5_hash,
                is_public=is_public,
            )
        except Exception:
            # if db fails, delete from s3
            s3_handler.delete_file(s3_key)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save document"
            )

        # trigger background ingestion
        # background_tasks.add_task(ingestion_pipeline, document.id, s3_key, db)
        # TODO: wire ingestion pipeline here

        logger.info(f"Document uploaded: {document.id} by user: {user_id}")

        return DocumentUploadResponse(
            id=str(document.id),
            file_name=document.file_name,
            file_size=document.file_size,
            status=document.status,
            is_public=document.is_public,
            created_at=document.created_at,
        )

    @staticmethod
    def get_all(user_id: str, db: Session) -> list[DocumentListResponse]:
        documents = DocumentCRUD.get_all_by_user(db, user_id)
        return [
            DocumentListResponse(
                id=str(doc.id),
                file_name=doc.file_name,
                file_size=doc.file_size,
                status=doc.status,
                is_public=doc.is_public,
                created_at=doc.created_at,
            )
            for doc in documents
        ]

    @staticmethod
    def get_by_id(document_id: str, user_id: str, db: Session) -> DocumentStatusResponse:
        document = DocumentCRUD.get_by_id(db, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # private doc can only be seen by owner
        if not document.is_public and str(document.user_id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        return DocumentStatusResponse(
            id=str(document.id),
            file_name=document.file_name,
            status=document.status,
            is_public=document.is_public,
            created_at=document.created_at,
            updated_at=document.updated_at,
        )

    @staticmethod
    def delete(document_id: str, user_id: str, db: Session) -> dict:
        document = DocumentCRUD.get_by_id(db, document_id)

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # only owner can delete
        if str(document.user_id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        # delete from s3
        s3_handler.delete_file(document.s3_key)

        # delete from db
        DocumentCRUD.delete(db, document_id)

        logger.info(f"Document deleted: {document_id} by user: {user_id}")

        return {"message": "Document deleted successfully"}