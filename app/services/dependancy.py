from app.utils.jwt_token_service import JWTHandler
from fastapi.security import HTTPAuthorizationCredentials
from fastapi import Depends


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(JWTHandler.oauth2_scheme)):
    return JWTHandler.decode_token(credentials.credentials)