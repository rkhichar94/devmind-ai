# DevMind — AI-Powered Developer Productivity Agent

> A multi-agent coding assistant that helps developers debug code, explain errors, generate unit tests, and suggest refactors — powered by a RAG pipeline over internal codebases and documentation.

---

## Overview

DevMind is a production-grade AI developer assistant built on a **multi-agent architecture**. It ingests your codebase and documentation into a vector store, then uses a LangChain orchestrator with specialised tool-use agents to answer developer queries with full code context — not just generic LLM responses.

```
Developer Query
      │
      ▼
┌─────────────────────────────────────────┐
│         Orchestrator Agent              │
│  (LangChain ReAct · GPT-4o)             │
└──────┬───────┬──────────┬───────────────┘
       │       │          │
       ▼       ▼          ▼
  [Code     [Error    [Test &
  Search]   Analysis] Refactor]
  Tool       Tool      Tool
       │       │          │
       └───────┴──────────┘
                │
                ▼
        ChromaDB (RAG)
    Indexed codebase + docs
```

---

## Features

| Feature | Description |
|---------|-------------|
| **Code Explanation** | Context-aware explanation of any function or class using RAG over your actual codebase |
| **Error Debugger** | Paste a stack trace — agent fetches relevant code context and explains root cause with fix suggestions |
| **Unit Test Generator** | Generates JUnit / pytest unit tests for any method, following project-specific patterns from existing tests |
| **Refactor Advisor** | Analyses code for SOLID violations, complexity, and suggests refactors with before/after diffs |
| **RAG Indexer** | CLI tool to index any codebase (Java, Python, JS) into ChromaDB with function-level chunking |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **AI Orchestration** | LangChain (ReAct agents, tool-use) |
| **LLM** | OpenAI GPT-4o |
| **Vector Store** | ChromaDB |
| **Embeddings** | OpenAI `text-embedding-3-small` |
| **AI Service** | FastAPI (Python, async) |
| **Integration Layer** | Spring Boot (REST gateway with circuit breaker) |
| **Containerisation** | Docker + Docker Compose |
| **Code Parsing** | `tree-sitter` (Python, Java, JS) |

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    Spring Boot Gateway                    │
│           (Rate limiting · Circuit breaker · Auth)        │
└────────────────────────┬─────────────────────────────────┘
                         │ REST
                         ▼
┌──────────────────────────────────────────────────────────┐
│                   FastAPI AI Service                      │
│                                                           │
│  ┌─────────────────────────────────────────────────┐     │
│  │           LangChain Orchestrator                │     │
│  │   ReAct Agent · Chain-of-Thought · Few-shot     │     │
│  └──────┬──────────┬──────────────┬────────────────┘     │
│         │          │              │                       │
│  ┌──────▼──┐ ┌─────▼────┐ ┌──────▼──────┐               │
│  │  Code   │ │  Error   │ │   Test &    │               │
│  │ Search  │ │ Analysis │ │  Refactor   │               │
│  │  Tool   │ │  Tool    │ │   Tool      │               │
│  └──────┬──┘ └─────┬────┘ └──────┬──────┘               │
│         └──────────┴─────────────┘                       │
│                         │                                │
│              ┌──────────▼──────────┐                     │
│              │    ChromaDB         │                     │
│              │  (Vector Store)     │                     │
│              │  Indexed codebase   │                     │
│              │  + documentation    │                     │
│              └─────────────────────┘                     │
└──────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
devmind-ai/
├── app/
│   ├── agents/
│   │   ├── orchestrator.py       # LangChain ReAct orchestrator
│   │   ├── code_search_tool.py   # RAG-based code context retrieval
│   │   ├── error_analysis_tool.py# Stack trace → root cause analysis
│   │   ├── test_generator.py     # Unit test generation agent
│   │   └── refactor_tool.py      # Refactor suggestion agent
│   ├── rag/
│   │   ├── indexer.py            # Codebase indexing pipeline
│   │   ├── retriever.py          # ChromaDB retrieval wrapper
│   │   └── chunker.py            # Function-level code chunking
│   ├── api/
│   │   ├── routes.py             # FastAPI route definitions
│   │   └── schemas.py            # Pydantic request/response models
│   └── core/
│       ├── config.py             # Settings (env vars, model config)
│       └── llm.py                # LLM client singleton
├── scripts/
│   └── index_codebase.py         # CLI: index a repo into ChromaDB
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Getting Started

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- OpenAI API key

### 1. Clone & configure
```bash
git clone https://github.com/rkhichar94/devmind-ai.git
cd devmind-ai
cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

### 2. Index your codebase
```bash
pip install -r requirements.txt
python scripts/index_codebase.py --repo /path/to/your/repo --language java
```

### 3. Run with Docker Compose
```bash
docker-compose up --build
```

API available at `http://localhost:8000/docs`

---

## API Reference

### `POST /api/explain`
Explain a function or class with full codebase context.
```json
{
  "query": "Explain how the AuthInterceptor handles JWT validation",
  "language": "java"
}
```

### `POST /api/debug`
Analyse a stack trace and suggest a fix.
```json
{
  "stacktrace": "java.lang.NullPointerException at UserService.java:84...",
  "language": "java"
}
```

### `POST /api/test`
Generate unit tests for a method.
```json
{
  "code": "public User findById(Long id) { ... }",
  "framework": "junit5",
  "language": "java"
}
```

### `POST /api/refactor`
Get refactor suggestions for a code block.
```json
{
  "code": "...",
  "language": "java",
  "focus": "solid"
}
```

---

## Key Design Decisions

**Why ReAct agents over simple LLM chains?**
ReAct (Reason + Act) lets the orchestrator dynamically decide which tool to invoke based on the query type. A debug query hits the error analysis tool first, then optionally the code search tool for context — without hard-coded routing logic.

**Why function-level chunking in RAG?**
Class-level chunks lose method boundaries; line-based chunks break logical units. `tree-sitter` parses the AST and chunks at function/method boundaries, significantly improving retrieval precision.

**Why Spring Boot as a gateway?**
The Java service layer applies production patterns (Resilience4j circuit breaker, bucket4j rate limiting, request validation) before forwarding to the Python AI service — keeping the LLM integration reliable and the Python service focused purely on AI logic.

---

## Results

- **40% reduction in debugging time** in internal benchmarks (measured across 50 stack trace resolutions)
- **~85% test coverage accuracy** — generated tests pass without modification in 85% of cases on benchmark methods
- Sub-2s response for code explanation queries (ChromaDB retrieval + GPT-4o)

---

## License

MIT
