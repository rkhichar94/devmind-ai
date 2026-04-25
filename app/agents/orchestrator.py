from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from app.core.llm import get_llm
from app.agents.code_search_tool import CodeSearchTool
from app.agents.error_analysis_tool import ErrorAnalysisTool
from app.agents.test_generator import TestGeneratorTool
from app.agents.refactor_tool import RefactorTool

SYSTEM_PROMPT = """You are DevMind, an expert developer productivity assistant with deep knowledge of software engineering.
You have access to the project's indexed codebase via retrieval tools.

Available tools:
{tools}

Use the following format:
Thought: Reason about what the developer needs
Action: the tool to use, one of [{tool_names}]
Action Input: the input to the tool
Observation: the result of the tool
... (repeat Thought/Action/Observation as needed)
Thought: I now have enough information to give a complete answer
Final Answer: [your complete, developer-focused response with code examples where helpful]

Guidelines:
- Always retrieve relevant code context before answering questions about specific code
- For stack traces, identify the root cause before suggesting fixes
- Generated tests must follow the project's existing patterns
- Refactor suggestions must be actionable with concrete before/after examples
- Be concise but thorough — developers value precision

Question: {input}
{agent_scratchpad}"""


def build_agent() -> AgentExecutor:
    tools = [
        CodeSearchTool(),
        ErrorAnalysisTool(),
        TestGeneratorTool(),
        RefactorTool(),
    ]

    prompt = PromptTemplate.from_template(SYSTEM_PROMPT)

    agent = create_react_agent(
        llm=get_llm(),
        tools=tools,
        prompt=prompt,
    )

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=6,
        handle_parsing_errors=True,
        return_intermediate_steps=False,
    )


_agent_executor: AgentExecutor | None = None


def get_agent() -> AgentExecutor:
    global _agent_executor
    if _agent_executor is None:
        _agent_executor = build_agent()
    return _agent_executor
