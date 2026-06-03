from sqlalchemy.orm import Session
from app.database.models.document import DocumentChunk
from app.utils.logger import logger


class ChunkCRUD:

    @staticmethod
    def create_many(db: Session, document_id: str, chunks: list[dict]) -> None:
        """
        Bulk insert all chunks for a document
        chunks: [{ chunk_index, chunk_text, page_no }]
        """
        try:
            chunk_objects = [
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=chunk["chunk_index"],
                    chunk_text=chunk["chunk_text"],
                    page_no=chunk["page_no"],
                )
                for chunk in chunks
            ]
            db.bulk_save_objects(chunk_objects)
            db.commit()
            logger.info(f"Saved {len(chunk_objects)} chunks for document: {document_id}")

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to save chunks for document {document_id}: {e}")
            raise

    @staticmethod
    def get_by_document(db: Session, document_id: str) -> list[DocumentChunk]:
        """Get all chunks for a document"""
        return db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document_id
        ).order_by(DocumentChunk.chunk_index).all()

    @staticmethod
    def delete_by_document(db: Session, document_id: str) -> None:
        """Delete all chunks for a document"""
        try:
            db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).delete()
            db.commit()
            logger.info(f"Deleted all chunks for document: {document_id}")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to delete chunks for document {document_id}: {e}")
            raise