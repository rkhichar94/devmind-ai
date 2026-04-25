from fastapi import APIRouter, HTTPException
from app.api.schemas import (
    ExplainRequest, DebugRequest, TestRequest, RefactorRequest, AgentResponse
)
from app.agents.orchestrator import get_agent

router = APIRouter(prefix="/api", tags=["devmind"])


@router.post("/explain", response_model=AgentResponse)
async def explain_code(request: ExplainRequest) -> AgentResponse:
    try:
        agent = get_agent()
        result = agent.invoke({"input": f"Explain the following (language: {request.language}): {request.query}"})
        return AgentResponse(result=result["output"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/debug", response_model=AgentResponse)
async def debug_error(request: DebugRequest) -> AgentResponse:
    try:
        agent = get_agent()
        result = agent.invoke({
            "input": f"Use the error_analysis tool to debug this stack trace (language: {request.language}):\n{request.stacktrace}"
        })
        return AgentResponse(result=result["output"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test", response_model=AgentResponse)
async def generate_tests(request: TestRequest) -> AgentResponse:
    try:
        agent = get_agent()
        tool_input = f"FRAMEWORK: {request.framework}\nCODE:\n{request.code}"
        result = agent.invoke({
            "input": f"Use the test_generator tool to generate tests. {tool_input}"
        })
        return AgentResponse(result=result["output"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor", response_model=AgentResponse)
async def refactor_code(request: RefactorRequest) -> AgentResponse:
    try:
        agent = get_agent()
        tool_input = f"FOCUS: {request.focus}\nCODE:\n{request.code}"
        result = agent.invoke({
            "input": f"Use the refactor_advisor tool to review this code. {tool_input}"
        })
        return AgentResponse(result=result["output"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "devmind-ai"}
