from langchain.tools import BaseTool
from pydantic import Field
from app.rag.retriever import CodeRetriever


class CodeSearchTool(BaseTool):
    name: str = "code_search"
    description: str = (
        "Search the indexed codebase for relevant functions, classes, or logic. "
        "Use this when you need context about how something is implemented. "
        "Input: a natural language query describing what code to find."
    )
    retriever: CodeRetriever = Field(default_factory=CodeRetriever)

    class Config:
        arbitrary_types_allowed = True

    def _run(self, query: str) -> str:
        chunks = self.retriever.retrieve(query, n_results=5)
        if not chunks:
            return "No relevant code found for this query."
        return self.retriever.format_context(chunks)

    async def _arun(self, query: str) -> str:
        return self._run(query)
