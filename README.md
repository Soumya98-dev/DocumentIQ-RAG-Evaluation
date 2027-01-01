# DocumentIQ — Insurance Knowledge Assistant

DocumentIQ is a document intelligence proof of concept (PoC) for insurance operations. It uses Retrieval-Augmented Generation (RAG) to help users ask questions about insurance policies, claims procedures, eligibility criteria, and operational guidelines, and receive answers grounded in the underlying documents.

The project focuses on retrieval quality, traceable evidence, answer reliability, and measurable evaluation rather than a generic chatbot.

## Business Use Case

Insurance teams frequently need to locate relevant information across policy manuals, process documents, and claims guidelines. DocumentIQ explores how a knowledge assistant can support these lookups while making the supporting evidence visible.

Example questions:

- What documents are required to submit a motor insurance claim?
- What exclusions apply to a particular policy?
- What is the procedure for escalating an incomplete claim?
- Does the knowledge base specify a deadline for submitting supporting documents?

The assistant is intended to assist information retrieval, not automate claim approvals, issue coverage determinations, or replace professional review.

## Initial PoC

The first milestone establishes a reproducible baseline using a small synthetic insurance knowledge base.

- Load Markdown and text documents with source metadata.
- Implement a simple retrieval baseline using keyword or document matching.
- Provide retrieved context to the OpenAI API for question answering.
- Add chunking, embeddings, and semantic vector retrieval.
- Return answers with traceable references to retrieved documents.
- Handle questions for which the available evidence is insufficient.
- Evaluate retrieval and answer quality using a small labeled dataset.

## Proposed Architecture

```mermaid
flowchart TD
    D[Synthetic insurance documents] --> P[Load and parse documents]
    P --> C[Chunk text and preserve metadata]
    C --> B[Baseline keyword retrieval]
    C --> E[Generate embeddings]
    E --> DB[(Vector store)]
    Q[User question] --> R[Retrieve relevant evidence]
    B --> R
    DB --> R
    R --> L[OpenAI API: grounded answer generation]
    L --> V[Validate response and citations]
    V --> A[Answer with sources or abstention]
    T[Labeled evaluation dataset] --> EV[Evaluation and regression tests]
    R -. Retrieved evidence .-> EV
    V -. Answer and citations .-> EV
```

Document ingestion and question answering are separate workflows. The initial baseline can run locally without a database. PostgreSQL and pgvector are planned for persistent embedding storage and hybrid retrieval.

## Technology Stack

| Component | Planned technology |
| --- | --- |
| Language | Python |
| Prototyping | Jupyter notebooks |
| LLM integration | OpenAI Python SDK |
| Embeddings | OpenAI Embeddings API |
| Initial retrieval | Python-based keyword or document matching |
| Persistent vector storage | PostgreSQL with pgvector |
| Keyword search | PostgreSQL full-text search |
| API | FastAPI |
| Schema validation | Pydantic, OpenAI Structured Outputs |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |
| Agent workflows (later) | LangGraph |
| Tool interoperability (later) | MCP Python SDK |

## Development Roadmap

| Milestone | Deliverable | Status |
| --- | --- | --- |
| M1 | Synthetic insurance knowledge base, document loading, baseline retrieval, and grounded question answering | Planned |
| M2 | Document chunking, embeddings, vector storage, and semantic retrieval | Planned |
| M3 | Source citations, structured responses, and insufficient-evidence handling | Planned |
| M4 | Labeled evaluation dataset, retrieval metrics, and answer-quality checks | Planned |
| M5 | FastAPI integration, persistent PostgreSQL/pgvector storage, automated tests, and reproducible setup | Planned |
| M6 | Hybrid search, metadata filtering, query rewriting, reranking, and regression evaluation | Planned |
| M7 | Observability, bounded retries, error handling, Docker, and CI | Planned |
| Post-v1 | Agentic retrieval with LangGraph and read-only MCP integration | Deferred |

## Evaluation Strategy

The evaluation dataset will include both answerable and unanswerable questions, with expected answers and labeled supporting evidence. An initial target is 10–15 human-reviewed cases, expanded as the system evolves.

| Metric | Purpose |
| --- | --- |
| Recall@k | Measure the proportion of labeled relevant evidence retrieved in the top k results. |
| MRR | Measure how early the first relevant result appears in the ranking. |
| Groundedness | Assess whether factual claims are supported by retrieved evidence. |
| Answer correctness | Compare answers against expected responses and supporting documents. |
| Citation validity | Verify that cited references correspond to actual retrieved evidence. |
| Abstention | Assess whether the system avoids unsupported answers when evidence is insufficient. |
| Latency | Track end-to-end request duration and p95 latency. |
| Estimated API cost | Track usage-based cost using observed token counts and applicable pricing. |

Deterministic checks will validate response structure and citation references. Groundedness and correctness require separate evaluation criteria and human-reviewed examples; valid citation identifiers alone do not establish factual accuracy.

## Future Extensions

- Hybrid retrieval and reranking improvements measured against the baseline.
- LangGraph for controlled query routing, retrieval refinement, and agentic RAG.
- A read-only MCP server exposing document search, question answering, and evaluation results through the verified service.

## Local Development

Installation instructions, environment variables, test commands, and API examples will be documented as the associated components are implemented.

## Learning Reference

The initial RAG learning path is informed by the Week 5 knowledge-assistant exercises in Ed Donner's *AI Engineer Core Track: LLM Engineering, RAG, QLoRA, Agents*. DocumentIQ develops its own insurance use case, implementation, and evaluation dataset.
