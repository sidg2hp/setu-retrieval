# Architecture and contracts

```mermaid
flowchart LR
    B[React workbench] --> G[Same-origin gateway]
    G --> A[FastAPI read-only API]
    A --> L[Serialized inference manager]
    A --> D[(PostgreSQL + pgvector)]
    L --> E[Pinned E5 or Nandi encoder]
    C[Research CLI] --> I[Checksum-bound NumPy artifacts]
    I --> S[Transactional seed command]
    S --> D
    C --> R[Versioned evaluation reports]
    R --> S
```

Local development uses Vite's same-origin proxy and a GPU API on port 8765. Container mode uses the built frontend, a CPU API and an Nginx gateway on loopback port 8080. Both query the same versioned corpus protocol.

## Persistence

`corpus_versions` identifies canonical passage content by hash. `documents` uses a composite document/corpus key. `model_versions` binds immutable name, revision and dimension. `embeddings` has composite document/corpus and model/dimension foreign keys, rejects NULL vectors and checks `vector_dims` against the declared dimension. `active_indexes` identifies complete model/corpus pairs. `evaluation_runs` stores completed result payloads; per-query research outputs remain files.

Corpus ingestion is idempotent. Index replacement occurs transactionally, with all document IDs checked against the exact corpus. Activation counts all corpus embeddings; incomplete indexes fail. Model identity includes revision, dimension and normalization. For a small fixed corpus, exact cosine ranking is simpler and avoids approximate-index recall confounding.

## Inference lifecycle

One encoder is GPU-resident per worker. A nonblocking lock admits one live search and responds 429 with Retry-After to overlapping requests. Cross-encoder changes unload the previous encoder first. End-to-end timings include load/switch work, database work and serialization. Warm encoder timings are reported separately.

Nandi uses a pinned model-specific search prompt and supported 128-dimensional prefixes in the demo. E5 uses native 384 dimensions. Spelling-normalized and hybrid methods use E5; there is no silent fallback to a different model. API method lists reflect complete active indexes. The experimental adapter is evaluated offline and not exposed as an available live method in this release.

## API

- `GET /health/live`: process liveness.
- `GET /health/ready`: database and active-index metadata readiness. First inference can still need model loading; warm it before serving traffic.
- `GET /api/v1/methods`: genuinely available methods and processing mode.
- `POST /api/v1/search`: query, method and top_k; returns ranked original passages, timing and version IDs.
- `GET /api/v1/benchmarks`: completed measured payloads.
- `GET /api/v1/benchmarks/{run_id}`: one completed run or 404.

Example:

```json
{"query":"Tara: मेरा रिफंड कब आएगा?","method":"nandi","top_k":5}
```

Queries normalize Unicode and whitespace, require 1–1,000 characters and top_k 1–20, and reject unknown fields/methods. Requests are capped at 16 KiB. Routine validation errors do not echo input text. Request IDs permit correlation without raw query logs. Nginx rate limits search and sets a self-origin content security policy.

There are no upload, remote-fetch, arbitrary model-ID or mutation endpoints. This does not implement multi-tenant authentication, public database access, or unrestricted document ingestion.

## Test isolation

Integration fixtures create UUID-named schemas and use SQLAlchemy schema translation to qualify every table. PostgreSQL's search path alone is insufficient once public application tables exist: reflection can otherwise reuse visible tables. A release regression exposed that mistake; the fixture was corrected and the test-only model records removed.
