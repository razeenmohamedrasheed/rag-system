from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.session import Session as SessionModel


class SessionCRUD:

    @staticmethod
    def create(db: Session, user_id: str, refresh_token: str, expire_days: int) -> SessionModel:
        session = SessionModel(
            user_id=user_id,
            refresh_token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(days=expire_days),
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session
    
    @staticmethod
    def revoke_all_by_user(db: Session, user_id: str) -> None:
        db.query(SessionModel).filter(
            SessionModel.user_id == user_id,
            SessionModel.is_revoked == False
        ).update({"is_revoked": True})
        db.commit()

    @staticmethod
    def get_by_refresh_token(db: Session, refresh_token: str) -> SessionModel | None:
        return db.query(SessionModel).filter(
            SessionModel.refresh_token == refresh_token,
            SessionModel.is_revoked == False,
            SessionModel.expires_at > datetime.utcnow()
        ).first()

    @staticmethod
    def revoke(db: Session, refresh_token: str) -> None:
        session = db.query(SessionModel).filter(
            SessionModel.refresh_token == refresh_token
        ).first()
        if session:
            session.is_revoked = True
            db.commit()