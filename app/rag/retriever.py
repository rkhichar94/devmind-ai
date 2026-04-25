import chromadb
from app.core.llm import get_embeddings
from app.core.config import settings


class CodeRetriever:
    def __init__(self):
        client = chromadb.HttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
        )
        self._collection = client.get_or_create_collection(
            name=settings.chroma_collection
        )
        self._embeddings = get_embeddings()

    def retrieve(self, query: str, n_results: int | None = None) -> list[dict]:
        k = n_results or settings.max_retrieval_results
        query_embedding = self._embeddings.embed_query(query)

        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

        chunks = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunks.append({
                "content": doc,
                "file_path": meta.get("file_path", ""),
                "symbol_name": meta.get("symbol_name", ""),
                "start_line": meta.get("start_line", 0),
                "language": meta.get("language", ""),
                "relevance_score": round(1 - dist, 4),
            })

        return chunks

    def format_context(self, chunks: list[dict]) -> str:
        parts = []
        for chunk in chunks:
            header = f"// {chunk['file_path']} (line {chunk['start_line']}) — {chunk['symbol_name']}"
            parts.append(f"{header}\n{chunk['content']}")
        return "\n\n---\n\n".join(parts)
