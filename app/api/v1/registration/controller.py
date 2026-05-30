from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas import RegisterRequest, RegisterResponse
from app.database.crud.user import UserCRUD
from app.utils.password import PasswordHandler


class RegistrationController:

    @staticmethod
    def register(payload: RegisterRequest, db: Session) -> RegisterResponse:

        # check email duplicate
        if UserCRUD.get_by_email(db, payload.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # check contact duplicate
        if payload.contact_number and UserCRUD.get_by_contact(db, payload.contact_number):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Contact number already registered"
            )

        # hash password
        hashed_password = PasswordHandler.hash(payload.password)

        # create user via crud
        try:
            user = UserCRUD.create(
                db=db,
                email=payload.email,
                contact_number=payload.contact_number,
                password_hash=hashed_password,
                role_id=payload.role_id,
            )
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Something went wrong while creating the user"
            )

        return RegisterResponse(
            id=str(user.id),
            email=user.email,
            contact_number=user.contact_number,
            role_id=user.role_id,
            is_active=user.is_active,
        )