from sqlalchemy.orm import Session
from app.models.documents import Document


class DocumentCRUD:

    @staticmethod
    def get_by_md5(db: Session, md5_hash: str) -> Document | None:
        return db.query(Document).filter(Document.md5_hash == md5_hash).first()

    @staticmethod
    def get_by_id(db: Session, document_id: str) -> Document | None:
        return db.query(Document).filter(Document.id == document_id).first()

    @staticmethod
    def get_all_by_user(db: Session, user_id: str) -> list[Document]:
        return db.query(Document).filter(Document.user_id == user_id).all()

    @staticmethod
    def create(
        db: Session,
        user_id: str,
        file_name: str,
        s3_key: str,
        file_size: int,
        md5_hash: str,
        is_public: bool = False,
    ) -> Document:
        document = Document(
            user_id=user_id,
            file_name=file_name,
            s3_key=s3_key,
            file_size=file_size,
            md5_hash=md5_hash,
            is_public=is_public,
            status="pending",
        )
        try:
            db.add(document)
            db.commit()
            db.refresh(document)
            return document
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def update_status(db: Session, document_id: str, status: str) -> None:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = status
            db.commit()

    @staticmethod
    def delete(db: Session, document_id: str) -> None:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            db.delete(document)
            db.commit()