from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    id: str
    file_name: str
    file_size: int
    status: str
    is_public: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    id: str
    file_name: str
    file_size: int
    status: str
    is_public: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentStatusResponse(BaseModel):
    id: str
    file_name: str
    status: str
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True