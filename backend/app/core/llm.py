from functools import lru_cache
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from app.core.config import settings
from app.core.vector_store import COLLECTIONS


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.model_name,
        api_key=settings.openai_api_key,
        temperature=0,
    )


@lru_cache(maxsize=1)
def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )


def get_vectorstore(collection_key: str) -> Chroma:
    """Return a LangChain Chroma vectorstore for the given collection."""
    collection_name = COLLECTIONS[collection_key]
    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        client_settings=None,  # uses default HTTP client via langchain-chroma env
        collection_metadata={"hnsw:space": "cosine"},
    )


def get_retriever(collection_key: str, use_compression: bool = True):
    """MMR retriever with optional contextual compression."""
    vectorstore = get_vectorstore(collection_key)
    base_retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": settings.rag_k,
            "fetch_k": settings.rag_fetch_k,
        },
    )
    if not use_compression:
        return base_retriever

    compressor = LLMChainExtractor.from_llm(get_llm())
    return ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=base_retriever,
    )
