from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Annotated

from app.models.rag import IngestRequest, IngestResponse
from app.services.indexer import (
    ingest_code_files,
    ingest_url,
    ingest_markdown,
    ingest_github_issues,
)

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/files", response_model=IngestResponse)
async def ingest_uploaded_files(
    files: list[UploadFile] = File(...),
    collection_key: str = Form(default="codebase"),
):
    """Upload one or more code files to be indexed into the vector store."""
    file_contents: list[tuple[str, str]] = []
    for f in files:
        content = await f.read()
        try:
            text = content.decode("utf-8", errors="replace")
        except Exception:
            continue
        file_contents.append((f.filename or "unknown", text))

    try:
        chunks = ingest_code_files(file_contents, collection_key)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return IngestResponse(
        collection_key=collection_key,
        chunks_added=chunks,
        message=f"Indexed {len(file_contents)} file(s) as {chunks} chunks",
    )


@router.post("/url", response_model=IngestResponse)
async def ingest_from_url(request: IngestRequest):
    """Crawl a documentation URL and index its content."""
    if request.source_type not in ("url",):
        raise HTTPException(status_code=400, detail="source_type must be 'url'")
    try:
        chunks = ingest_url(request.source_ref, request.collection_key)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return IngestResponse(
        collection_key=request.collection_key,
        chunks_added=chunks,
        message=f"Indexed URL as {chunks} chunks",
    )


@router.post("/github", response_model=IngestResponse)
async def ingest_from_github(request: IngestRequest):
    """Fetch GitHub issues/PRs for a repo and index them."""
    if request.source_type != "github_repo":
        raise HTTPException(status_code=400, detail="source_type must be 'github_repo'")
    try:
        chunks = ingest_github_issues(
            request.source_ref,
            token=request.github_token,
            collection_key=request.collection_key,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return IngestResponse(
        collection_key=request.collection_key,
        chunks_added=chunks,
        message=f"Indexed GitHub issues/PRs as {chunks} chunks",
    )
