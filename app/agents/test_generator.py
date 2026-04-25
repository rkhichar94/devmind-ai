from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage
from pydantic import Field
from app.core.llm import get_llm
from app.rag.retriever import CodeRetriever

FEW_SHOT_JUNIT5 = """
// Example of project test pattern (few-shot):
@ExtendWith(MockitoExtension.class)
class UserServiceTest {
    @Mock private UserRepository userRepository;
    @InjectMocks private UserService userService;

    @Test
    @DisplayName("should return user when valid id provided")
    void findById_validId_returnsUser() {
        // given
        Long userId = 1L;
        User expected = new User(userId, "test@example.com");
        when(userRepository.findById(userId)).thenReturn(Optional.of(expected));

        // when
        User result = userService.findById(userId);

        // then
        assertThat(result).isEqualTo(expected);
        verify(userRepository).findById(userId);
    }
}
"""

TEST_PROMPT = """You are an expert Java/Python test engineer. Generate comprehensive unit tests for the following code.

Code to Test:
{code}

Existing Test Pattern (follow this style):
{few_shot}

Relevant Codebase Context (for understanding dependencies):
{context}

Framework: {framework}

Requirements:
- Follow the given/when/then structure
- Cover: happy path, null inputs, edge cases, exception scenarios
- Use Mockito for dependencies (Java) or unittest.mock (Python)
- Each test must have a descriptive @DisplayName or docstring
- Group related tests with @Nested classes (JUnit5) or inner classes (pytest)

Generate complete, compilable test code."""


class TestGeneratorTool(BaseTool):
    name: str = "test_generator"
    description: str = (
        "Generate unit tests for a given code snippet. "
        "Input format: 'FRAMEWORK: junit5|pytest\\nCODE:\\n<code here>'"
    )
    retriever: CodeRetriever = Field(default_factory=CodeRetriever)

    class Config:
        arbitrary_types_allowed = True

    def _run(self, input_text: str) -> str:
        framework, code = self._parse_input(input_text)
        chunks = self.retriever.retrieve(f"test examples for {code[:200]}", n_results=3)
        context = self.retriever.format_context(chunks) if chunks else "No additional context."

        few_shot = FEW_SHOT_JUNIT5 if framework == "junit5" else ""
        prompt = TEST_PROMPT.format(
            code=code,
            few_shot=few_shot,
            context=context,
            framework=framework,
        )
        response = get_llm().invoke([HumanMessage(content=prompt)])
        return response.content

    def _parse_input(self, text: str) -> tuple[str, str]:
        if "FRAMEWORK:" in text and "CODE:" in text:
            parts = text.split("CODE:", 1)
            framework_line = parts[0].strip()
            framework = framework_line.replace("FRAMEWORK:", "").strip().lower()
            code = parts[1].strip()
            return framework, code
        return "junit5", text

    async def _arun(self, input_text: str) -> str:
        return self._run(input_text)
