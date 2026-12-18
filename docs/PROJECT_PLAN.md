# DocumentIQ — Project Plan

**Project:** Applied GenAI — Document Intelligence, RAG, Evaluation & MCP  
**Repository:** DocumentIQ-RAG-Evaluation  
**Status:** Planning; implementation not yet verified  
**Primary goal:** Learn GenAI engineering by implementing and testing a working system.  
**Secondary goal:** Build a portfolio project for Python Backend and Applied AI/GenAI Engineer roles.

---

## 1. What I am building

DocumentIQ will be a FastAPI service that ingests documents, retrieves relevant evidence, and uses the OpenAI API to answer questions with traceable source citations. It will measure retrieval quality and answer reliability using a labeled evaluation dataset.

The engineering problem is not just generating an answer. It is determining whether the answer is supported by the available evidence, recognizing when evidence is insufficient, and detecting whether a system change makes results worse.

### Example workflow

1. Ingest a text-based policy document.
2. Extract text and split it into identifiable chunks.
3. Generate embeddings and store them with source metadata.
4. Retrieve relevant passages for a question.
5. Generate an answer using only the retrieved passages.
6. Validate that citations refer to those passages.
7. Evaluate the answer against known evidence and expected answers.
8. Record latency, token usage, estimated cost, and operational failures.

Use public or synthetic documents only. Do not send confidential PwC/client documents, personal information, or credentials to the API.

## 2. Scope and release strategy

### V1 — RAG and evaluation

- OpenAI API integration through the Python SDK.
- TXT and text-based PDF ingestion; no OCR requirement.
- Chunking, embeddings, PostgreSQL/pgvector and semantic retrieval.
- Hybrid retrieval using PostgreSQL full-text search and semantic search.
- FastAPI endpoints for ingestion, search and question answering.
- Source citations, structured outputs and insufficient-evidence handling.
- Versioned evaluation dataset, retrieval metrics and answer-quality evaluation.
- Regression experiments comparing retrieval or generation configurations.
- Bounded retries, timeouts, structured logs and cost estimation.
- Pytest, Docker Compose, GitHub Actions and reproducible documentation.

### V1.1 — MCP integration

After the V1 release criteria pass, expose selected DocumentIQ capabilities through a read-only MCP server. Test tool execution with an MCP-compatible client and document the result.

### Deliberately deferred

- Multi-agent orchestration and OpenAI Agents SDK.
- Hosted OpenAI Evals integration (local evaluation is required for V1).
- Custom frontend, streaming UI, OCR and fine-tuning.
- Redis, task queues, Kubernetes and distributed infrastructure.
- Public production deployment, multi-tenancy and enterprise SSO.
- Managed OpenAI File Search as a replacement for the custom retrieval pipeline.

V1 is a local, single-user demonstration, not a production-ready multi-tenant service. Do not expose it publicly without adding and verifying appropriate authentication and access controls.

## 3. Technology stack and rationale

| Area | Technology | Why |
|---|---|---|
| Language and API | Python, FastAPI | Backend service and HTTP interfaces |
| Models and schemas | Pydantic | Input and output validation |
| Persistence | PostgreSQL, SQLAlchemy, Alembic | Relationships, constraints and repeatable migrations |
| Semantic retrieval | pgvector | Store embeddings and experiment with similarity search |
| Keyword retrieval | PostgreSQL full-text search | Lexical matching and hybrid retrieval |
| LLM | OpenAI Python SDK and Responses API | Evidence-grounded answer generation |
| Embeddings | OpenAI Embeddings API | Semantic representations of documents and queries |
| Structured outputs | OpenAI Structured Outputs | Constrain supported model responses to a defined schema |
| PDF parsing | pypdf or equivalent local parser | Extract text and page references from text-based PDFs |
| Evaluation | Python, JSONL, Pytest | Versioned labeled cases and reproducible experiments |
| Local deployment | Docker, Docker Compose | Repeatable application and PostgreSQL environment |
| CI | GitHub Actions | Automated quality checks and deterministic tests |
| MCP (V1.1) | Official MCP Python SDK | Expose verified application capabilities to AI clients |

Use the OpenAI SDK directly before adding any orchestration framework. Do not add LangChain simply to collect another framework on the CV.

Keep model IDs, embedding dimensions, retrieval parameters, and prompt versions configurable. Select available models after testing quality and cost; pin the settings used by each evaluation run.

**Cost constraint:** ChatGPT Plus does not automatically provide unlimited API usage. Set up API billing separately, begin with small controlled requests, track spending and configure applicable usage alerts. Treat alerts as notifications, not guaranteed spending caps. Avoid live API calls on every CI run.

## 4. Architecture

```mermaid
flowchart TD
    D[Public or synthetic documents] --> P[Parse and chunk]
    P --> E[OpenAI Embeddings API]
    P --> DB[(PostgreSQL + pgvector)]
    E --> DB
    U[User question] --> API[FastAPI]
    API --> R[Semantic and keyword retrieval]
    DB --> R
    R --> G[OpenAI Responses API]
    G --> V[Schema and citation validation]
    V --> A[Answer with citations or abstention]
    T[Versioned dataset] --> EV[Evaluation runner]
    R -. retrieval results .-> EV
    V -. generated answers .-> EV
    API -. timings and usage .-> O[Structured logs]
    H[MCP client] -. post-v1 .-> M[MCP server]
    M -. post-v1 .-> API
```

Keep ingestion, retrieval, generation and evaluation separate so each can be tested independently. Use ordinary functions and modules until there is a demonstrated reason to introduce more abstraction.

## 5. Suggested repository structure

Introduce files as needed, rather than creating an empty directory tree on day one.

```text
DocumentIQ-RAG-Evaluation/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── api/
│   └── services/
│       ├── ingestion.py
│       ├── embeddings.py
│       ├── retrieval.py
│       ├── generation.py
│       └── validation.py
├── migrations/
├── scripts/
├── evals/
│   ├── datasets/
│   ├── runner.py
│   └── metrics.py
├── tests/
├── docs/
│   └── PROJECT_PLAN.md
├── .github/workflows/
├── .env.example
├── .gitignore
├── pyproject.toml
├── Dockerfile
├── compose.yaml
└── README.md
```

Add an MCP module only during V1.1. Adapt this layout to actual needs; do not refactor prematurely.

## 6. Learning and implementation roadmap

Each phase follows the same cycle: **learn the minimum concept → implement one small task → test → explain → commit.**

Do not complete an entire RAG or agent course before writing code. Learn the concept needed for the next task, then use it immediately.

### Phase 0 — OpenAI API fundamentals

**Learn first**
- API keys, environment variables, model identifiers, input and output tokens.
- OpenAI Python SDK and the Responses API request/response flow.
- Difference between generation, embeddings, structured outputs and function calling.
- Basic API errors and cost calculation from usage.

**Build immediately**
1. Set up a Python environment with `uv` (or the existing repository package manager).
2. Add the OpenAI SDK; configure the key through an environment variable.
3. Write a small script that sends a question and prints the answer and token usage.
4. Ask the model a question about a short, hard-coded passage; compare with a question that cannot be answered from the passage.
5. Inspect a simple embedding response and its vector length.

**Done when**
- A real API call succeeds.
- A missing key produces a clear error; secrets are not committed.
- I can explain the request, response, usage, and why an embedding is different from generated text.
- The setup is reproducible.

### Phase 1 — Document ingestion and chunking

**Learn just in time**
- Text extraction versus OCR; document/chunk identifiers.
- Chunk size, overlap, metadata, word-based versus token-based chunking.

**Build**
1. Read a small TXT document and return its content.
2. Extract text and page metadata from a text-based PDF.
3. Implement a simple chunking function and assign stable chunk identifiers.
4. Preserve document name/ID, page where available, chunk index and offsets where supported.
5. Reject unsupported formats, oversized files, malformed inputs and empty extracted text with clear errors.

Start with a few public or synthetic documents. Keep ingestion synchronous and local until a real need for background processing emerges.

**Done when**
- At least three sample documents can be parsed reproducibly.
- Each chunk can be traced to the correct source.
- Tests cover normal, empty, unsupported and boundary-size inputs.
- I can explain how chunk sizes and overlap affect retrieval.

### Phase 2 — Embeddings, PostgreSQL and vector retrieval

**Learn**
- Embedding dimensions, semantic similarity, cosine distance and nearest-neighbor search.
- PostgreSQL vector extension, constraints, indexing trade-offs and SQLAlchemy/Alembic integration.

**Build**
1. Create a dedicated local PostgreSQL database, separate from LibraryCore.
2. Enable pgvector in that database and record the migration/setup steps.
3. Define document and chunk tables, with foreign keys and unique chunk positions.
4. Generate embeddings for sample chunks using the OpenAI SDK.
5. Store text, vectors and metadata. Track the embedding model and dimension.
6. Embed a query and implement exact top-k vector retrieval.
7. Expose a simple search endpoint and return source references with similarity/distance scores.

Do not add approximate vector indexes until there is a sufficient corpus and a comparison justifies them. Never mix vectors produced by incompatible models or dimensions in one search space.

**Done when**
- Documents and embeddings persist across restarts.
- A hand-checked query retrieves the expected evidence.
- Re-ingestion does not silently create duplicate chunks.
- An integration test verifies retrieval against PostgreSQL with known fixture vectors.
- I can explain the query ranking and difference between a vector and a relational foreign key.

### Phase 3 — Baseline RAG and question-answering API

**Learn**
- RAG flow, relevance, context windows, prompt construction, hallucination risk.
- Difference between retrieved evidence and the LLM's pre-existing knowledge.

**Build**
1. Connect the retrieval function to the OpenAI Responses API.
2. Construct a prompt containing question, numbered evidence references and instructions to abstain if evidence is insufficient.
3. Implement the question-answering endpoint.
4. Return answer text plus retrieved source references, initially with a simple format.
5. Test several answerable and unanswerable questions against the same corpus.

**Done when**
- A question flows through retrieval, prompt construction and answer generation.
- The returned evidence is inspectable.
- Empty retrieval does not trigger an unsupported answer.
- Automated tests mock the API and verify the exact evidence supplied to generation.
- A small manual live smoke test works with the selected model.

This is the first end-to-end demo. It is a milestone, not V1 completion.

### Phase 4 — Hybrid retrieval and citations

**Learn**
- Lexical matching versus semantic matching.
- PostgreSQL full-text search, metadata filtering and rank fusion.
- Why scores from different retrieval methods cannot be added without considering their scales.

**Build**
1. Add full-text keyword retrieval.
2. Implement metadata filtering and verify filters apply to both retrieval paths.
3. Implement rank-based fusion (for example, reciprocal rank fusion).
4. Deduplicate results and choose a final top-k context.
5. Return stable chunk identifiers, document references and PDF pages where available.
6. Compare vector-only, keyword-only and hybrid retrieval on the same questions.

**Done when**
- Exact terminology and semantic questions are both tested.
- Source filtering is enforced consistently.
- Citation IDs correspond to real retrieved chunks.
- Retrieval results and configuration are reproducible.
- I can explain why hybrid retrieval is worth its extra complexity, or document when it is not better.

### Phase 5 — Structured outputs and guardrails

**Learn**
- JSON Schema, OpenAI Structured Outputs and Pydantic models.
- Schema validity versus factual correctness.
- Prompt injection from untrusted document content.
- Why a model-generated confidence score is not proof of reliability.

**Build**
1. Define a typed response containing status, answer and citation references.
2. Integrate Structured Outputs with the selected supported model.
3. Validate citation identifiers against the actual retrieved evidence.
4. Handle invalid responses, refusals, incomplete responses and insufficient evidence explicitly.
5. Treat document text as untrusted data; design prompts that distinguish evidence from instructions.
6. Test documents containing instruction-like text, fabricated citations and irrelevant evidence.

Suggested statuses: `answered`, `insufficient_evidence`. Operational errors should follow the API error contract, not masquerade as abstention.

**Done when**
- Invalid citation references cannot be returned as valid answers.
- The API handles an empty result, malformed response and provider failure predictably.
- A small adversarial test suite is documented.
- I can explain that structural validation cannot prove every factual claim is supported.

### Phase 6 — Evaluation and regression testing

**Learn**
- Ground truth, labeled datasets, Recall@k, MRR and evaluation rubrics.
- Retrieval metrics versus answer correctness, groundedness and abstention.
- LLM-as-judge limitations, bias and human calibration.

**Build**
1. Create a versioned JSONL dataset with an initial 20 cases; target 30–50 reviewed cases by V1 if feasible.
2. Include direct factual, paraphrased, keyword-sensitive, multi-evidence and unanswerable cases.
3. Label expected answers, answerability and relevant evidence. Retain document/page or span references so labels can be remapped when chunk boundaries change.
4. Write deterministic retrieval metric functions and test them with small known examples.
5. Run a baseline and compare at least one meaningful configuration change.
6. Evaluate answer correctness and groundedness using a documented human rubric; optionally automate with an LLM judge calibrated against reviewed examples.
7. Record versioned outputs, settings, failures and a summary report.
8. Add deterministic regression tests; keep live model-quality runs separately triggered and report variability.

**Done when**
- The same dataset runs against two configurations.
- Retrieval metric calculations have unit tests.
- Results include unanswerable cases and individual failures, not just averages.
- A regression can be identified, reproduced and explained.
- I can distinguish an actual measured improvement from noise on a small dataset.

### Phase 7 — Reliability, observability, Docker and release

**Learn**
- Transient versus permanent failures, timeouts, bounded retries and rate limits.
- Structured logging, health checks, CI, environment configuration and containerization.

**Build**
1. Configure bounded retries and timeouts without stacking uncontrolled retry layers.
2. Make ingestion failures observable and avoid marking partially indexed documents as ready.
3. Log request IDs, stage durations, model usage, estimated costs and error types without logging secrets or raw private content.
4. Create Dockerfile and Compose configuration for app and pgvector-enabled PostgreSQL.
5. Verify database initialization and migrations from a clean setup.
6. Configure CI to run deterministic tests and build checks; keep secrets and paid calls out of routine PR runs.
7. Update README with setup instructions, architecture, API examples, evaluation table, costs and limitations.
8. Verify final release and tag V1.

**Done when**
- The application runs from a clean checkout with documented configuration.
- Core tests pass locally and in CI.
- Live smoke tests and evaluation results are recorded separately from mocked tests.
- Failures, costs and known limitations are documented honestly.

### Phase 8 — MCP integration (V1.1)

**Learn**
- MCP host/client/server roles, tool discovery, tool schemas, resources and prompts.
- Local stdio transport; understand remote transport and security boundaries.
- Difference between MCP tools and native OpenAI function calling.

**Build**
1. Use the official MCP Python SDK to expose one local tool, `search_documents`.
2. Test discovery, valid input, invalid input and service failure with an MCP client.
3. Reuse the existing DocumentIQ API; do not duplicate retrieval or generation code.
4. Add further tools individually: `ask_question`, `get_document`, `list_documents`, `get_evaluation_results`.
5. Connect to a compatible MCP client and demonstrate one end-to-end request.
6. Document tool schemas, client configuration, service errors, and local trust assumptions.

These tools are read-only with respect to the document corpus, though asking questions can incur API cost. Limit requests and do not expose arbitrary SQL, unrestricted filesystem access or secrets. Remote MCP requires proper authentication, authorization and deployment security; it is not required for V1.1.

**Done when**
- A client discovers and successfully invokes the implemented tools.
- Tool results have traceable citations where applicable.
- Invalid parameters and unavailable backend responses are handled.
- The MCP server is tested and documented, and V1 behavior has not regressed.

## 7. Proposed API and database design

Implement only the endpoints needed by the current phase. Final endpoint details may evolve.

| Endpoint | Purpose |
|---|---|
| `GET /health` | Application liveness; separately document dependency readiness |
| `POST /documents` | Ingest a supported document |
| `GET /documents` | List indexed documents |
| `GET /documents/{id}` | Retrieve source metadata |
| `POST /search` | Return ranked evidence chunks with metadata |
| `POST /questions` | Generate an answer with citations or abstention |

Run evaluation through a local command initially rather than a public API that could trigger paid model calls.

### Minimum data model

| Entity | Intended fields |
|---|---|
| Document | ID, name, content hash, media type, ingestion status, timestamps |
| Chunk | ID, document ID, sequence/index, text, page/offset metadata, embedding, embedding model |
| Evaluation case | Case ID, question, answerability, expected answer, labeled evidence references |
| Evaluation run | Run ID, dataset version, configuration, metrics, per-case outputs and errors |

Store evaluation cases and reports in versioned files initially. A separate evaluation database schema is not necessary until querying run history requires it.

## 8. Evaluation and measurement

| Metric | Interpretation |
|---|---|
| Recall@k | Retrieved relevant evidence items / labeled relevant items |
| MRR | Mean reciprocal rank of the first relevant result for answerable queries |
| Citation validity | Proportion of supplied citations resolving to actual retrieved evidence |
| Groundedness | Whether answer claims are supported by retrieved evidence, under a defined rubric |
| Answer correctness | Whether the answer agrees with the reviewed expected answer |
| Abstention behavior | Fraction of unanswerable questions correctly declined, and answerable questions incorrectly declined |
| Latency | Retrieval, generation and total request duration; report median and p95 with sample count |
| Estimated cost | Model/embedding usage multiplied by applicable rates, with pricing and date noted |
| Failure rate | Failed requests / attempted requests, separated by error category |

Do not compute retrieval recall on cases with no relevant labeled evidence; report unanswerable cases separately. A valid citation ID does not establish factual groundedness.

For each experiment record:
- Dataset version and sample size; code commit.
- Retrieval mode, top-k, fusion settings and chunking configuration.
- Model and embedding model, prompt version and generation settings.
- Metrics, failed examples, timing, costs and limitations.

Start with a measured baseline before setting improvement targets. Never invent a performance figure or claim production accuracy from a small test corpus.

## 9. Testing strategy

| Category | What to test |
|---|---|
| Unit | Parsing, chunk boundaries, fusion, metric calculations, citation validation |
| API | Request validation, missing resources, abstention, error response structure |
| Database integration | Migrations, constraints, persistence, vector retrieval and metadata filters |
| Provider integration | Small opt-in OpenAI smoke tests; mocked responses for ordinary CI |
| Regression | Fixed dataset and configuration comparisons, deterministic invariants, reviewed failure cases |
| MCP (V1.1) | Tool discovery, schemas, backend mapping, errors and end-to-end invocation |

Prioritize correctness and critical failure paths over a target test count. Mocking a provider does not prove that live model answers are correct.

## 10. Schedule and workload

No hard completion date has been assumed. The following is a proposed learning estimate, in focused sessions of approximately 60–90 minutes. Actual duration depends on debugging and familiarity with the concepts.

| Phase | Indicative sessions |
|---|---:|
| OpenAI API basics | 2–3 |
| Ingestion and chunking | 3–4 |
| Embeddings and database retrieval | 4–6 |
| Baseline RAG | 3–4 |
| Hybrid retrieval and citations | 4–6 |
| Structured outputs and guardrails | 3–5 |
| Evaluation and regression testing | 5–8 |
| Reliability, Docker, CI and release | 4–6 |
| MCP extension (after V1) | 3–5 |

V1 estimate: 28–42 focused sessions, roughly 28–63 hours, excluding larger rewrites or unexpected blockers. This is a planning range, not a promise.

While LibraryCore V1 is the primary January 10 target, use one or two short sessions per week for DocumentIQ Phase 0 or Phase 1 without delaying the backend release. Increase DocumentIQ time once LibraryCore's required work is verified. Do not postpone the planned January 15 job applications until DocumentIQ or MCP is complete.

Within a typical session:
1. 15–25 minutes: read the relevant concept or API documentation.
2. 35–50 minutes: implement one concrete task.
3. 10–15 minutes: run tests, write notes and commit.

A session can end mid-task; do not move to a later task until the current one is verified.

## 11. Working agreement with Codex / AI mentor

Act as a senior Python and GenAI engineering mentor.

- Inspect actual repository state and this plan before proposing the next task.
- Give exactly one manageable implementation task at a time.
- Explain the underlying concept, why it is needed, and the files involved.
- Explain trade-offs and define observable acceptance criteria.
- Do not write the complete solution before I attempt it; use incremental hints.
- Review my implementation, actual test output, security, errors and design choices.
- Do not auto-implement features or rewrite working components without explicit direction.
- Require me to explain what the code does and why.
- Suggest critical tests, not dozens of unnecessary cases.
- Verify the task before proceeding; commit meaningful checkpoints.
- Keep the README honest about planned, in-progress and verified features.
- Do not introduce extra tools or scope to compensate for a delayed milestone.

Phase 0's first task is the only task to start now: make a minimal OpenAI Responses API call in a standalone Python script, with the API key supplied via an environment variable, and inspect the response and token usage.

## 12. Release checklist

### V1
- [ ] Minimal OpenAI API and embedding calls verified
- [ ] Supported documents ingested with traceable sources
- [ ] PostgreSQL/pgvector persistence and migrations verified
- [ ] Semantic, keyword and hybrid retrieval implemented and tested
- [ ] Question-answering API returns grounded answers or abstention
- [ ] Structured responses and citation checks implemented
- [ ] Reviewed dataset and evaluation runs recorded
- [ ] Baseline versus changed configuration results documented
- [ ] API errors, retries, telemetry and cost tracking verified
- [ ] Docker and CI verified, clean setup documented
- [ ] README updated with limitations and actual results

### V1.1
- [ ] MCP client discovers and invokes implemented tools
- [ ] Tool validation, failure handling and backend reuse verified
- [ ] MCP configuration and local/remote security boundaries documented
- [ ] V1 regression checks still pass

The goal is not to collect OpenAI products, frameworks or GitHub topics. The goal is to independently build, test, explain and demonstrate a system whose reliability can be evaluated with evidence.
