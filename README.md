# DocumentIQ — RAG, Evaluation & MCP

DocumentIQ is a planned document question-answering service built around Retrieval-Augmented Generation (RAG) using the OpenAI API. It aims to retrieve relevant evidence from documents, generate answers with source citations, and evaluate whether those answers are actually supported by the retrieved content.

The focus is on retrieval quality, answer reliability, and measurable evaluation rather than building another document chatbot.

> **Status:** Planning - implementation has not started.

The core retrieval pipeline will be implemented independently using PostgreSQL and pgvector. A later MCP server will expose document intelligence capabilities to compatible AI applications.

## Objectives

- Retrieve relevant information from ingested documents.
- Generate evidence-backed answers with traceable citations.
- Abstain when the available evidence is insufficient.
- Measure retrieval quality, answer groundedness, and correctness.
- Detect regressions introduced by changes to prompts, retrieval settings, or models.
- Track latency, token usage, estimated API cost, and failures.
- Expose document search, question answering, and evaluation results through MCP after the core system is verified.

## Planned Features

| Area | Scope |
| --- | --- |
| Document ingestion | Parse documents, extract text, preserve source metadata, and split text into chunks. |
| Embeddings and storage | Generate chunk embeddings and store them in PostgreSQL using pgvector. |
| Hybrid retrieval | Combine semantic vector search and PostgreSQL full-text search with metadata filtering. |
| Answer generation | Generate evidence-backed answers using the OpenAI Responses API with source citations. |
| Validation and guardrails | Use OpenAI Structured Outputs and Pydantic; validate citation references and handle insufficient evidence. |
| Evaluation | Build a labeled dataset containing questions, expected answers, and relevant evidence. |
| Regression testing | Compare retrieval methods, chunking configurations, prompts, and models against the same evaluation dataset. |
| Observability | Record request latency, token usage, estimated cost, and error information. |
| Reliability | Handle timeouts, transient API errors, rate limits, and bounded retries. |
| MCP integration | Expose document search, question answering, and evaluation results through a read-only MCP server after v1. |

## Technology Stack

| Component | Planned technology |
| --- | --- |
| Language | Python |
| API | FastAPI |
| Schema validation | Pydantic |
| Database | PostgreSQL |
| Vector search | pgvector |
| Keyword search | PostgreSQL full-text search |
| LLM integration | OpenAI Python SDK, Responses API |
| Structured responses | OpenAI Structured Outputs, Pydantic |
| Embedding generation | OpenAI Embeddings API |
| MCP integration (post-v1) | MCP Python SDK |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions (planned) |

## Proposed Architecture

```mermaid
flowchart TD
    D[Documents] --> P[Parsing and chunking]
    P --> E[OpenAI Embeddings API]
    E --> DB[(PostgreSQL + pgvector)]
    P --> DB
    Q[User question] --> API[FastAPI]
    API --> R[Hybrid retrieval and metadata filters]
    DB --> R
    R --> L[OpenAI Responses API]
    L --> V[Structured Outputs and citation validation]
    V --> A[Answer with citations or abstention]
    T[Labeled evaluation dataset] --> EV[Evaluation and regression tests]
    R -. Retrieval results .-> EV
    V -. Answer and citations .-> EV
    API -. Request telemetry .-> O[Structured logs]
    H[MCP-compatible AI application] -. Post-v1 .-> M[MCP server]
    M -. Tool calls .-> API
```

Document ingestion and question answering are separate workflows. Evaluation will use fixed, versioned test cases to compare configurations and identify failures.

## Planned MCP Integration (Post-v1)

The MCP server will reuse the verified DocumentIQ API rather than duplicate retrieval or generation logic. Initial tools will be read-only:

| Tool | Purpose |
| --- | --- |
| `search_documents` | Retrieve relevant chunks and source metadata. |
| `ask_question` | Return an evidence-backed answer or abstention. |
| `get_document` | Retrieve authorized document content and metadata. |
| `list_documents` | Discover accessible documents. |
| `get_evaluation_results` | Retrieve recorded evaluation metrics. |

Tool inputs, errors, timeouts, and access boundaries will be tested. Initial integration can run locally; remote deployment requires authentication and authorization. MCP will not replace the core RAG pipeline.

## Evaluation Strategy

| Metric | What it measures |
| --- | --- |
| Recall@k | Proportion of labeled relevant evidence retrieved in the top k results. |
| MRR | How early the first relevant result appears in the retrieval ranking. |
| Groundedness | Whether factual claims in the answer are supported by the retrieved evidence. |
| Answer correctness | Whether an answer is factually consistent with the expected answer. |
| Citation validity | Whether cited references correspond to actual retrieved chunks. |
| Latency | End-to-end request duration, including p95 across evaluation requests. |
| Cost | Estimated model API cost based on token usage and applicable pricing. |

The evaluation dataset will include answerable and unanswerable questions. Deterministic checks can validate response structure and citation references, but cannot establish factual groundedness on their own. Groundedness and correctness will require explicit evaluation criteria and human-reviewed examples.

## Development Roadmap

| Phase | Deliverable | Status |
| --- | --- | --- |
| 1 | Document ingestion, parsing, and chunking | Planned |
| 2 | Embeddings, PostgreSQL/pgvector, and vector retrieval | Planned |
| 3 | Baseline RAG pipeline and question-answering API | Planned |
| 4 | Hybrid retrieval, metadata filtering, and source citations | Planned |
| 5 | Structured outputs, citation validation, and abstention | Planned |
| 6 | Labeled dataset, evaluation metrics, and regression tests | Planned |
| 7 | Reliability, logging, Docker, CI, and reproducible documentation | Planned |
| 8 | MCP server, tool integration, and client testing (post-v1) | Planned |

## Scope

The initial release will prioritize a working, reproducible RAG pipeline and its evaluation. MCP is a post-v1 extension. OpenAI Agents SDK and OpenAI Evals may be explored after the baseline is verified, but are not required for v1. A custom frontend, multi-agent workflows, fine-tuning, and distributed infrastructure are outside the initial scope.

The OpenAI API requires separate API billing; a ChatGPT subscription is not a substitute. Model selection will be based on measured quality, latency, and cost rather than assuming a particular model is best.

## Local Development

Setup instructions, environment variables, database initialization, API examples, and test commands will be documented once the corresponding components are implemented.
