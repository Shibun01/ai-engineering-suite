from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    github_token: str = ""

    model_name: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"

    chroma_host: str = "localhost"
    chroma_port: int = 8001

    # Guardrail thresholds
    confidence_threshold: float = 0.7

    # RAG context budget (tokens)
    max_context_tokens: int = 3000

    # MMR retrieval params
    rag_k: int = 6
    rag_fetch_k: int = 20
    chunk_size: int = 512
    chunk_overlap: int = 64

    log_level: str = "INFO"


settings = Settings()
