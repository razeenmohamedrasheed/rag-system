from sqlalchemy.orm import Session
from app.models.user import User


class UserCRUD:

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_by_contact(db: Session, contact_number: str) -> User | None:
        return db.query(User).filter(User.contact_number == contact_number).first()

    @staticmethod
    def get_by_id(db: Session, user_id: str) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def create(db: Session, email: str, contact_number: str | None, password_hash: str, role_id: int) -> User:
        user = User(
            email=email,
            contact_number=contact_number,
            password_hash=password_hash,
            role_id=role_id,
        )
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception:
            db.rollback()
            raise