from pydantic import BaseModel, Field


class SearchQuery(BaseModel):
    query: str
    collection_keys: list[str] = Field(
        default=["codebase", "public_docs", "wikis", "github"],
        description="Which collections to search",
    )
    k: int = Field(default=6, ge=1, le=20)


class RetrievedChunk(BaseModel):
    chunk_id: str
    content: str
    source: str = Field(description="File path, URL, or issue reference")
    collection: str
    score: float = Field(ge=0, le=1, description="Cosine similarity score")


class RetrievedContext(BaseModel):
    query: str
    chunks: list[RetrievedChunk]
    total_tokens: int


class IngestRequest(BaseModel):
    collection_key: str = Field(description="One of: codebase, public_docs, wikis, github")
    source_type: str = Field(description="One of: file, url, github_repo, markdown")
    source_ref: str = Field(description="URL, file path, or GitHub repo slug owner/repo")
    github_token: str | None = None


class IngestResponse(BaseModel):
    collection_key: str
    chunks_added: int
    message: str
