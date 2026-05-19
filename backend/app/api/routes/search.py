from fastapi import APIRouter, HTTPException

from app.models.rag import SearchQuery, RetrievedContext
from app.services.rag_service import retrieve_context

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=RetrievedContext)
async def search_docs(query: SearchQuery) -> RetrievedContext:
    """
    Retrieve relevant documentation/code chunks for an arbitrary query.
    Used by the frontend RAG search sidebar.
    """
    try:
        return retrieve_context(query.query, collection_keys=query.collection_keys)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
