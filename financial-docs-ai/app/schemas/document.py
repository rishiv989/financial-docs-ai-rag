from pydantic import BaseModel
from pydantic.types import UUID4
from datetime import datetime

class DocumentResponse(BaseModel):
    id: UUID4
    title: str
    company_name: str
    document_type: str
    file_path: str
    uploaded_by: UUID4
    created_at: datetime

    class Config:
        from_attributes = True
