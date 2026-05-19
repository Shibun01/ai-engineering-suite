import chromadb
from chromadb.config import Settings as ChromaSettings
from functools import lru_cache
from app.core.config import settings


@lru_cache(maxsize=1)
def get_chroma_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


COLLECTIONS = {
    "codebase": "uploaded_codebase",
    "public_docs": "public_library_docs",
    "wikis": "internal_wikis",
    "github": "github_issues_prs",
}


def get_or_create_collection(name: str) -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )
