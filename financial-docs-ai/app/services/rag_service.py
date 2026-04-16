from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from sentence_transformers import SentenceTransformer, CrossEncoder
import uuid

from app.core.config import settings

# GLOBALLY LOAD MODELS for extreme memory performance
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

qdrant_client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
COLLECTION_NAME = "financial_docs"

try:
    qdrant_client.get_collection(collection_name=COLLECTION_NAME)
except Exception:
    qdrant_client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=qdrant_models.VectorParams(size=384, distance=qdrant_models.Distance.COSINE)
    )

def index_document_logic(doc_id: str, file_path: str, metadata: dict):
    from app.utils.text_extractor import extract_text_and_chunk
    
    chunks = extract_text_and_chunk(file_path)
    if not chunks:
        return {"status": "failed", "reason": "No readable text extracted from PDF instance"}
    
    texts = [c["text"] for c in chunks]
    vectors = embedding_model.encode(texts, batch_size=32, show_progress_bar=False)
    
    points = []
    for idx, chunk in enumerate(chunks):
        payload = {
            "document_id": doc_id,
            "text": chunk["text"],
            "page_number": chunk["page_map"],
            "company_name": metadata.get("company_name", ""),
            "document_type": metadata.get("document_type", "")
        }
        points.append(qdrant_models.PointStruct(id=str(uuid.uuid4()), vector=vectors[idx].tolist(), payload=payload))
        
    qdrant_client.upsert(collection_name=COLLECTION_NAME, points=points)
    return {"status": "success", "chunks_indexed": len(points)}

def remove_document_vectors(doc_id: str):
    qdrant_client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=qdrant_models.FilterSelector(
            filter=qdrant_models.Filter(must=[qdrant_models.FieldCondition(key="document_id", match=qdrant_models.MatchValue(value=doc_id))])
        )
    )

def semantic_search_with_rerank(query: str, top_k: int = 5, filter_company: str = None, filter_doc_type: str = None):
    """Executes dense vector similarity followed by deep semantic re-ranking via MS-MARCO."""
    if not query or not query.strip():
        return []
        
    query_vector = embedding_model.encode(query).tolist()
    
    # Enable Hybrid Filtering
    must_conditions = []
    if filter_company:
        must_conditions.append(qdrant_models.FieldCondition(key="company_name", match=qdrant_models.MatchValue(value=filter_company)))
    if filter_doc_type:
        must_conditions.append(qdrant_models.FieldCondition(key="document_type", match=qdrant_models.MatchValue(value=filter_doc_type)))
        
    filter_obj = qdrant_models.Filter(must=must_conditions) if must_conditions else None

    # Fetch Top 20 Candidates using absolute Cosine Speed
    raw_results = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=filter_obj,
        limit=20
    ).points
    
    if not raw_results:
        return []
        
    # CrossEncoder Reranking execution mapping
    pairs = [(query, hit.payload.get("text", "")) for hit in raw_results]
    rerank_scores = cross_encoder.predict(pairs)
    
    # Zip together and override fast-cosine score with deep-semantic score
    for idx, hit in enumerate(raw_results):
        hit.score = rerank_scores[idx]
        
    raw_results.sort(key=lambda x: x.score, reverse=True)
    final_hits = raw_results[:top_k]
    
    import math
    def sigmoid(x):
        return 1 / (1 + math.exp(-x))
        
    output = []
    for hit in final_hits:
        prob_score = sigmoid(float(hit.score))
        if prob_score > 0.05: # Only return if it has at least a 5% baseline semantic correlation
            output.append({
                "score": prob_score,
                "text": hit.payload.get("text", ""),
                "document_id": hit.payload.get("document_id"),
                "page_number": hit.payload.get("page_number", None),
                "company_name": hit.payload.get("company_name", None)
            })
    return output

def get_document_context(doc_id: str):
    points, _ = qdrant_client.scroll(
        collection_name=COLLECTION_NAME,
        scroll_filter=qdrant_models.Filter(must=[qdrant_models.FieldCondition(key="document_id", match=qdrant_models.MatchValue(value=doc_id))]),
        limit=1000
    )
    return [p.payload for p in points]
