from pydantic import BaseModel, Field
from enum import Enum


class Language(str, Enum):
    java = "java"
    python = "python"


class TestFramework(str, Enum):
    junit5 = "junit5"
    pytest = "pytest"


class RefactorFocus(str, Enum):
    solid = "solid"
    complexity = "complexity"
    dry = "dry"
    performance = "performance"
    all = "all"


class ExplainRequest(BaseModel):
    query: str = Field(..., min_length=5, description="Natural language query about the codebase")
    language: Language = Language.java


class DebugRequest(BaseModel):
    stacktrace: str = Field(..., min_length=10, description="Full stack trace or error message")
    language: Language = Language.java


class TestRequest(BaseModel):
    code: str = Field(..., min_length=10, description="Code to generate tests for")
    framework: TestFramework = TestFramework.junit5
    language: Language = Language.java


class RefactorRequest(BaseModel):
    code: str = Field(..., min_length=10, description="Code to refactor")
    language: Language = Language.java
    focus: RefactorFocus = RefactorFocus.all


class AgentResponse(BaseModel):
    result: str
    tokens_used: int | None = None
