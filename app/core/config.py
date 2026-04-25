from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"

    chroma_host: str = "chromadb"
    chroma_port: int = 8001
    chroma_collection: str = "devmind_codebase"

    max_retrieval_results: int = 8
    chunk_overlap: int = 50

    class Config:
        env_file = ".env"


settings = Settings()
