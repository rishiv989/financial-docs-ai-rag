from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles, get_current_user
from app.models.user import User
from app.models.document import Document
from app.services.rag_service import index_document_logic, remove_document_vectors, semantic_search_with_rerank, get_document_context
from app.schemas.rag import SearchRequest, SearchResponse

router = APIRouter()

@router.post("/index-document/{doc_id}")
def index_document_endpoint(
    doc_id: str, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_roles(["ADMIN", "ANALYST"]))
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Fatal: System cannot locate SQL Document bounds")
        
    metadata = {
        "company_name": doc.company_name,
        "document_type": doc.document_type
    }
    background_tasks.add_task(index_document_logic, str(doc.id), doc.file_path, metadata)
    return {"message": "Document secured. RAG Extraction Pipeline executing asynchronously in Background Task"}

@router.delete("/remove-document/{doc_id}")
def remove_rag_document(
    doc_id: str, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_roles(["ADMIN"]))
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Fatal: Document identity non-existent")
    remove_document_vectors(doc_id)
    return {"message": f"Successfully scrubbed contextual AI data for Document {doc_id}"}

@router.post("/search", response_model=SearchResponse)
def execute_semantic_search(
    request: SearchRequest,
    current_user: User = Depends(get_current_user)
):
    """Executes dense vector similarity followed by ML Cross-Encoder precise Reranking."""
    results = semantic_search_with_rerank(
        query=request.query,
        top_k=request.top_k,
        filter_company=request.filter_company,
        filter_doc_type=request.filter_doc_type
    )
    return {"results": results}

@router.get("/context/{doc_id}")
def fetch_document_context(
    doc_id: str,
    current_user: User = Depends(get_current_user)
):
    """Fetches all chunked payloads associated to a specific document."""
    chunks = get_document_context(doc_id)
    return {"document_id": doc_id, "total_chunks": len(chunks), "context": chunks}
