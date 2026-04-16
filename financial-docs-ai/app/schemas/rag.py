from pydantic import BaseModel
from typing import List, Optional

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filter_company: Optional[str] = None
    filter_doc_type: Optional[str] = None

class SearchResult(BaseModel):
    score: float
    text: str
    document_id: str
    page_number: Optional[int] = None
    company_name: Optional[str] = None

class SearchResponse(BaseModel):
    results: List[SearchResult]
