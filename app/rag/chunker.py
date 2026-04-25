import tree_sitter_java as tsjava
import tree_sitter_python as tspython
from tree_sitter import Language, Parser
from dataclasses import dataclass
from pathlib import Path

LANGUAGES = {
    "java": Language(tsjava.language()),
    "python": Language(tspython.language()),
}

FUNCTION_QUERIES = {
    "java": "(method_declaration) @method (constructor_declaration) @constructor",
    "python": "(function_definition) @function",
}


@dataclass
class CodeChunk:
    content: str
    file_path: str
    language: str
    start_line: int
    end_line: int
    symbol_name: str


def chunk_file(file_path: str, language: str) -> list[CodeChunk]:
    lang = LANGUAGES.get(language)
    if not lang:
        raise ValueError(f"Unsupported language: {language}")

    source = Path(file_path).read_bytes()
    parser = Parser(lang)
    tree = parser.parse(source)

    query = lang.query(FUNCTION_QUERIES[language])
    captures = query.captures(tree.root_node)

    chunks = []
    source_lines = source.decode("utf-8", errors="replace").splitlines()

    for node, _ in captures:
        start = node.start_point[0]
        end = node.end_point[0] + 1
        content = "\n".join(source_lines[start:end])
        symbol_name = _extract_symbol_name(node, language)

        chunks.append(CodeChunk(
            content=content,
            file_path=file_path,
            language=language,
            start_line=start + 1,
            end_line=end,
            symbol_name=symbol_name,
        ))

    return chunks


def _extract_symbol_name(node, language: str) -> str:
    for child in node.children:
        if child.type == "identifier":
            return child.text.decode("utf-8", errors="replace")
    return "unknown"
