from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage
from app.core.llm import get_llm

REFACTOR_PROMPT = """You are a senior software architect specialising in clean code and SOLID principles.

Analyse the following code and provide refactor suggestions.

Code:
{code}

Focus Areas: {focus}

Provide a structured review:

## Issues Found
List each issue with:
- **Issue**: what is wrong
- **Principle violated**: (SRP, OCP, DRY, complexity, etc.)
- **Severity**: High / Medium / Low

## Refactored Code
Provide the complete refactored version with inline comments explaining key changes.

## Summary of Changes
Bullet points of what changed and why.

Be concrete — show actual before/after code, not just advice."""

VALID_FOCUS = {"solid", "complexity", "dry", "performance", "readability", "all"}


class RefactorTool(BaseTool):
    name: str = "refactor_advisor"
    description: str = (
        "Analyse code and suggest refactors based on SOLID principles, complexity, or DRY violations. "
        "Input format: 'FOCUS: solid|complexity|dry|performance|all\\nCODE:\\n<code here>'"
    )

    def _run(self, input_text: str) -> str:
        focus, code = self._parse_input(input_text)
        prompt = REFACTOR_PROMPT.format(code=code, focus=focus)
        response = get_llm().invoke([HumanMessage(content=prompt)])
        return response.content

    def _parse_input(self, text: str) -> tuple[str, str]:
        if "FOCUS:" in text and "CODE:" in text:
            parts = text.split("CODE:", 1)
            focus = parts[0].replace("FOCUS:", "").strip().lower()
            code = parts[1].strip()
            return focus if focus in VALID_FOCUS else "all", code
        return "all", text

    async def _arun(self, input_text: str) -> str:
        return self._run(input_text)
