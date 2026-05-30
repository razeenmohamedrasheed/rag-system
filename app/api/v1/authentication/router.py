from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.authentication import LoginRequest, LoginResponse, RefreshRequest, RefreshResponse
from app.api.v1.authentication.controller import AuthController

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, status_code=200)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return AuthController.login(payload, db)


@router.post("/refresh", response_model=RefreshResponse, status_code=200)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    return AuthController.refresh(payload, db)