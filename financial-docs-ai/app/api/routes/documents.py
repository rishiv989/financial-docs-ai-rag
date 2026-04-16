from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List

from app.api.deps import get_db, get_current_user, require_roles
from app.schemas.document import DocumentResponse
from app.services.document_service import create_document, get_documents, get_document, delete_document
from app.utils.file_handler import save_file
from app.models.user import User

router = APIRouter()

@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    title: str = Form(...),
    company_name: str = Form(...),
    document_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "ANALYST"]))
):
    """Execute raw file write streams strictly limited to Analyst/Admin level authority."""
    # 1. Pipeline executes disk ingestion barrier logic 
    file_path = save_file(file)
    
    # 2. Transact document properties and attach the user mapping
    doc = create_document(
        db=db, 
        title=title, 
        company_name=company_name, 
        document_type=document_type, 
        file_path=file_path, 
        user_id=str(current_user.id)
    )
    
    return doc

@router.get("/", response_model=List[DocumentResponse])
def get_all_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Fetch all native global documents. Accessible by basic credential authentication."""
    return get_documents(db)

@router.get("/{id}", response_model=DocumentResponse)
def get_single_document(id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_document(db, id)

@router.delete("/{id}")
def wipe_document(id: str, db: Session = Depends(get_db), current_user: User = Depends(require_roles(["ADMIN"]))):
    """Isolated highly privileged deletion operation mapping cascading drop limits natively to file paths."""
    return delete_document(db, id)