from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import re


class RegisterRequest(BaseModel):
    email: EmailStr
    contact_number: Optional[str] = None
    password: str
    role_id: int

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one number")
        if not re.search(r"[!@#$%^&*]", v):
            raise ValueError("Password must contain at least one special character (!@#$%^&*)")
        return v

    @field_validator("contact_number")
    @classmethod
    def validate_contact(cls, v):
        if v and not re.match(r"^\d{10}$", v):
            raise ValueError("Contact number must be 10 digits")
        return v

    @field_validator("role_id")
    @classmethod
    def validate_role(cls, v):
        if v not in [1, 2]:
            raise ValueError("role_id must be 1 (admin) or 2 (user)")
        return v


class RegisterResponse(BaseModel):
    id: str
    email: str
    contact_number: Optional[str]
    role_id: int
    is_active: bool

    class Config: 
        from_attributes = True