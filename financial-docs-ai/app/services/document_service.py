import os
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.document import Document
from app.utils.file_handler import delete_file_from_disk

def create_document(db: Session, title: str, company_name: str, document_type: str, file_path: str, user_id: str):
    doc = Document(
        title=title,
        company_name=company_name,
        document_type=document_type,
        file_path=file_path,
        uploaded_by=user_id
    )
    db.add(doc)
    try:
        db.commit()
        db.refresh(doc)
        return doc
    except Exception as e:
        db.rollback()
        # Clean up orphaned physical file natively
        delete_file_from_disk(file_path)
        raise HTTPException(status_code=500, detail="Database transaction failed, scrubbed orphaned physical file successfully.")

def get_documents(db: Session):
    return db.query(Document).all()

def get_document(db: Session, doc_id: str):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document instance not found.")
    return doc

def delete_document(db: Session, doc_id: str):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document instance not found.")
        
    volatile_file_path = doc.file_path
    
    db.delete(doc)
    db.commit()
    
    # Execute Cascade Deletion down into the raw byte layout 
    delete_file_from_disk(volatile_file_path)
    
    return {"message": "Document entity and associated physical filesystem chunk deleted securely."}
