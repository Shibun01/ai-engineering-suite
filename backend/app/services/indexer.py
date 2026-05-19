"""
Indexer service: ingest code files, web docs, markdown wikis, and GitHub issues/PRs
into the appropriate ChromaDB collection.
"""

from __future__ import annotations
import logging
import uuid
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    WebBaseLoader,
    RecursiveUrlLoader,
    UnstructuredMarkdownLoader,
)
from langchain_chroma import Chroma

from app.core.config import settings
from app.core.llm import get_embeddings
from app.services.rag_service import get_splitter
from app.core.vector_store import COLLECTIONS

log = logging.getLogger(__name__)

_SUPPORTED_CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go",
    ".rs", ".cpp", ".c", ".h", ".cs", ".rb", ".php", ".swift",
}


def _add_docs_to_collection(docs: list[Document], collection_key: str) -> int:
    """Chunk, embed, and add documents to ChromaDB. Returns number of chunks added."""
    if not docs:
        return 0

    splitter = get_splitter()
    chunks = splitter.split_documents(docs)

    # Assign stable chunk IDs based on content hash for idempotency
    for chunk in chunks:
        if "chunk_id" not in chunk.metadata:
            chunk.metadata["chunk_id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.page_content))

    collection_name = COLLECTIONS[collection_key]
    vectorstore = Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        collection_metadata={"hnsw:space": "cosine"},
    )
    vectorstore.add_documents(chunks)
    log.info("Indexed %d chunks into collection '%s'", len(chunks), collection_name)
    return len(chunks)


# ── Ingestion strategies ──────────────────────────────────────────────────

def ingest_code_files(file_contents: list[tuple[str, str]], collection_key: str = "codebase") -> int:
    """
    Ingest uploaded code files.
    file_contents: list of (filename, text_content) tuples
    """
    docs: list[Document] = []
    for filename, content in file_contents:
        ext = Path(filename).suffix.lower()
        if ext not in _SUPPORTED_CODE_EXTENSIONS:
            log.debug("Skipping unsupported file type: %s", filename)
            continue
        docs.append(Document(page_content=content, metadata={"source": filename}))
    return _add_docs_to_collection(docs, collection_key)


def ingest_url(url: str, collection_key: str = "public_docs", recursive: bool = True) -> int:
    """Crawl a documentation URL and index its content."""
    try:
        if recursive:
            loader = RecursiveUrlLoader(url=url, max_depth=2)
        else:
            loader = WebBaseLoader(web_paths=[url])
        docs = loader.load()
        return _add_docs_to_collection(docs, collection_key)
    except Exception as exc:
        log.error("URL ingestion failed for %s: %s", url, exc)
        raise


def ingest_markdown(file_path: str, collection_key: str = "wikis") -> int:
    """Ingest a single markdown file."""
    loader = UnstructuredMarkdownLoader(file_path)
    docs = loader.load()
    return _add_docs_to_collection(docs, collection_key)


def ingest_github_issues(repo_slug: str, token: str | None = None, max_issues: int = 200,
                          collection_key: str = "github") -> int:
    """
    Fetch open + closed issues and PRs from a GitHub repo and index them.
    repo_slug: "owner/repo"
    """
    try:
        from github import Github  # PyGithub
    except ImportError:
        raise RuntimeError("PyGithub not installed — add 'PyGithub' to requirements.txt")

    gh = Github(token or settings.github_token or None)
    repo = gh.get_repo(repo_slug)

    docs: list[Document] = []
    for issue in repo.get_issues(state="all")[:max_issues]:
        body = issue.body or ""
        text = f"Issue #{issue.number}: {issue.title}\n{body}"
        docs.append(Document(
            page_content=text,
            metadata={
                "source": issue.html_url,
                "issue_number": issue.number,
                "state": issue.state,
                "is_pr": issue.pull_request is not None,
            },
        ))

    return _add_docs_to_collection(docs, collection_key)
