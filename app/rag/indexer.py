import chromadb
from pathlib import Path
from app.rag.chunker import chunk_file, CodeChunk
from app.core.llm import get_embeddings
from app.core.config import settings

EXTENSION_LANGUAGE_MAP = {
    ".java": "java",
    ".py": "python",
}


class CodebaseIndexer:
    def __init__(self):
        self._client = chromadb.HttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
        )
        self._collection = self._client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )
        self._embeddings = get_embeddings()

    def index_repository(self, repo_path: str, language: str | None = None) -> int:
        root = Path(repo_path)
        files = self._collect_files(root, language)
        total = 0
        for file_path in files:
            lang = EXTENSION_LANGUAGE_MAP[Path(file_path).suffix]
            try:
                chunks = chunk_file(file_path, lang)
                self._upsert_chunks(chunks)
                total += len(chunks)
                print(f"  Indexed {len(chunks)} chunks from {file_path}")
            except Exception as e:
                print(f"  Skipped {file_path}: {e}")
        return total

    def _collect_files(self, root: Path, language: str | None) -> list[str]:
        extensions = (
            [ext for ext, lang in EXTENSION_LANGUAGE_MAP.items() if lang == language]
            if language
            else list(EXTENSION_LANGUAGE_MAP.keys())
        )
        return [
            str(p) for ext in extensions
            for p in root.rglob(f"*{ext}")
            if ".git" not in p.parts and "node_modules" not in p.parts
        ]

    def _upsert_chunks(self, chunks: list[CodeChunk]) -> None:
        if not chunks:
            return

        documents = [c.content for c in chunks]
        embeddings = self._embeddings.embed_documents(documents)
        ids = [f"{c.file_path}::{c.start_line}" for c in chunks]
        metadatas = [
            {
                "file_path": c.file_path,
                "language": c.language,
                "start_line": c.start_line,
                "end_line": c.end_line,
                "symbol_name": c.symbol_name,
            }
            for c in chunks
        ]

        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
