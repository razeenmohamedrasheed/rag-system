from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.authentication import LoginRequest, LoginResponse, RefreshRequest, RefreshResponse
from app.database.crud.authentication import AuthCRUD
from app.database.crud.session_handling_crud import SessionCRUD
from app.utils.password import PasswordHandler
from app.utils.jwt_token_service import JWTHandler
from app.core.config import settings


class AuthController:

    @staticmethod
    def login(payload: LoginRequest, db: Session) -> LoginResponse:

        # check user exists
        user = AuthCRUD.get_by_email(db, payload.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # check user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive"
            )

        # verify password
        if not PasswordHandler.verify(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid password"
            )
        SessionCRUD.revoke_all_by_user(db, str(user.id))

        # generate tokens
        access_token = JWTHandler.create_access_token(
            user_id=str(user.id),
            role_id=user.role_id
        )
        refresh_token = JWTHandler.create_refresh_token(
            user_id=str(user.id),
            role_id=user.role_id
        )
        # save refresh token to sessions table
        SessionCRUD.create(
            db=db,
            user_id=str(user.id),
            refresh_token=refresh_token,
            expire_days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        return LoginResponse(
            message="Login successful",
            email=user.email,
            role_id=user.role_id,
            access_token=access_token,
            refresh_token=refresh_token,
        )

    @staticmethod
    def refresh(payload: RefreshRequest, db: Session) -> RefreshResponse:

        # decode refresh token → get user_id and role_id
        token_data = JWTHandler.decode_token(payload.refresh_token)

        # make sure it's actually a refresh token
        if token_data.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        # check session in DB → valid, not revoked, not expired
        session = SessionCRUD.get_by_refresh_token(db, payload.refresh_token)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session not found or expired, please login again"
            )

        # create new access token using user_id from refresh token
        new_access_token = JWTHandler.create_access_token(
            user_id=token_data["sub"],
            role_id=token_data["role_id"]
        )

        return RefreshResponse(
            access_token=new_access_token,
        )