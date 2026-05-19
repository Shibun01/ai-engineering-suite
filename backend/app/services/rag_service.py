"""
RAG service: chunk → embed → retrieve → compress → budget-enforce.
"""

from __future__ import annotations
import logging
import tiktoken

from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.core.config import settings
from app.core.llm import get_embeddings, get_retriever
from app.models.rag import RetrievedChunk, RetrievedContext

log = logging.getLogger(__name__)

_enc = tiktoken.get_encoding("cl100k_base")


def _count_tokens(text: str) -> int:
    return len(_enc.encode(text))


def get_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


def _enforce_context_budget(chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    """Drop lowest-scored chunks until total tokens fit within MAX_CONTEXT_TOKENS."""
    budget = settings.max_context_tokens
    ordered = sorted(chunks, key=lambda c: c.score, reverse=True)
    kept: list[RetrievedChunk] = []
    used = 0
    for chunk in ordered:
        tokens = _count_tokens(chunk.content)
        if used + tokens <= budget:
            kept.append(chunk)
            used += tokens
        else:
            log.debug("RAG budget: dropped chunk %s (%d tokens)", chunk.chunk_id, tokens)
    return kept


def retrieve_context(query: str, collection_keys: list[str] | None = None) -> RetrievedContext:
    """
    Retrieve relevant chunks across one or more collections.
    Returns deduplicated, budget-enforced context.
    """
    if collection_keys is None:
        collection_keys = list(["codebase", "public_docs", "wikis", "github"])

    all_chunks: list[RetrievedChunk] = []
    seen_ids: set[str] = set()

    for key in collection_keys:
        try:
            retriever = get_retriever(key, use_compression=True)
            docs: list[Document] = retriever.invoke(query)
            for doc in docs:
                chunk_id = doc.metadata.get("chunk_id", doc.metadata.get("id", ""))
                if not chunk_id or chunk_id in seen_ids:
                    continue
                seen_ids.add(chunk_id)
                all_chunks.append(
                    RetrievedChunk(
                        chunk_id=chunk_id,
                        content=doc.page_content,
                        source=doc.metadata.get("source", "unknown"),
                        collection=key,
                        score=float(doc.metadata.get("score", 0.5)),
                    )
                )
        except Exception as exc:
            log.warning("RAG retrieval failed for collection '%s': %s", key, exc)

    budgeted = _enforce_context_budget(all_chunks)
    total_tokens = sum(_count_tokens(c.content) for c in budgeted)

    return RetrievedContext(query=query, chunks=budgeted, total_tokens=total_tokens)


def format_context_for_prompt(context: RetrievedContext) -> str:
    """Serialise retrieved chunks into a prompt-ready string with chunk IDs."""
    lines: list[str] = ["### Retrieved Context\n"]
    for chunk in context.chunks:
        lines.append(f"[chunk_id={chunk.chunk_id}] (source: {chunk.source})")
        lines.append(chunk.content)
        lines.append("")
    return "\n".join(lines)
