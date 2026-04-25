from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage
from pydantic import Field
from app.core.llm import get_llm
from app.rag.retriever import CodeRetriever

ANALYSIS_PROMPT = """You are an expert debugger. Analyse the following stack trace and relevant codebase context.

Stack Trace:
{stacktrace}

Relevant Codebase Context:
{context}

Provide:
1. **Root Cause** — the exact reason this error occurred
2. **Affected Code** — point to the specific file and line
3. **Fix** — concrete code change to resolve it
4. **Prevention** — how to prevent this class of error in future

Be specific. Reference the actual code from the context."""


class ErrorAnalysisTool(BaseTool):
    name: str = "error_analysis"
    description: str = (
        "Analyse a stack trace or error message and identify the root cause with a fix. "
        "Input: the full stack trace or error message text."
    )
    retriever: CodeRetriever = Field(default_factory=CodeRetriever)

    class Config:
        arbitrary_types_allowed = True

    def _run(self, stacktrace: str) -> str:
        chunks = self.retriever.retrieve(stacktrace, n_results=6)
        context = self.retriever.format_context(chunks) if chunks else "No codebase context available."

        prompt = ANALYSIS_PROMPT.format(stacktrace=stacktrace, context=context)
        response = get_llm().invoke([HumanMessage(content=prompt)])
        return response.content

    async def _arun(self, stacktrace: str) -> str:
        return self._run(stacktrace)
