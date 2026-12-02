# Setu · सेतु

**Search across scripts. Measure what survives compression.**

[Open the free research demo](https://setu-sidg.vercel.app) · [Hosted scope and setup](docs/VERCEL_DEMO.md). The free deployment runs real BM25 search and the recorded study explorers; dense inference remains available in the full CPU/PostgreSQL deployment.

Setu is a Hindi–English retrieval workbench and reproducible study of script robustness and compact embeddings. It combines a live PostgreSQL-backed search application with controlled experiments on FrontiersMind's EmbeddingNandi-150M and multilingual E5-small.

![Setu search workbench](docs/screenshots/search-desktop.png)

## What this project asks

Does shrinking an embedding preserve retrieval equally for native Hindi and Romanised queries? Can a small adaptation run improve a multilingual baseline? What remains reliable enough to deploy on a 6 GB laptop GPU?

The project includes a bilingual search UI, BM25/dense/hybrid retrieval, a supported Matryoshka dimension study, a train-only LoRA experiment, versioned indexes, migrations, a read-only API, a CPU container deployment and testable reproduction commands.

The v0.2 extension adds a **Failure Explorer**, 80 frozen AI-authored casual-style diagnostic questions plus six no-answer cases, a development-selected repair/fusion experiment, and measured PostgreSQL storage/SQL latency. Repair added no Recall@5 benefit; all outcomes and limitations are retained. These questions are **not human-authored or human-reviewed natural Hinglish evidence**. See the [diagnostic study](docs/V02_STUDY.md) and [persistent hosting recipe](docs/HOSTING.md).

## Observed results

External protocol: 100 original **MIRACL Hindi development queries**, native plus mechanical ITRANS versions, searched against **3,342 qrels-derived candidate passages**. These are **candidate-pool scores**, not official full-corpus MIRACL results. ITRANS is not natural Hinglish.

| Method | Native Hindi Recall@5 | ITRANS Recall@5 |
|---|---:|---:|
| BM25 | 54.6% | 3.0% |
| E5-small, 384d | 74.3% | 1.2% |
| EmbeddingNandi, 768d | 72.3% | 22.5% |
| EmbeddingNandi, 512d | 73.3% | 23.3% |
| EmbeddingNandi, 256d | 71.6% | 23.9% |
| EmbeddingNandi, 128d | 68.8% | 20.5% |

128d uses **83.3% fewer raw float32 vector bytes** than 768d. Native Recall@5 changes by −3.52 percentage points; the paired 95% bootstrap interval is approximately [−8.07, +0.73] points. This small sample does not establish equivalence or a universal optimum. Vector truncation does not shrink encoder weights or avoid inference.

The controlled synthetic collection has 160 passages and 800 queries. E5 development Recall@5 rose from 98.33% to 99.44% after 40 LoRA optimizer steps, but **all methods reached the final synthetic test ceiling**. The appropriate conclusion is that this test is too easy to establish an adaptation benefit. Human review of the authored collection is pending.

Actual RTX 3050 run: 40 adaptation steps in 28.6 seconds; approximately 626 MiB peak allocated CUDA tensors. Local warm API p50/p95 measured 112/193 ms over 20 requests. These are small local measurements, not production load guarantees. The non-root CPU image also passed a real Hindi search through its gateway.

See [research report](docs/RESEARCH.md), [failure analysis](docs/FAILURE_ANALYSIS.md), and [machine-readable artifacts](artifacts/reports/). An [automated real-UI walkthrough](https://github.com/sidg2hp/setu-retrieval/releases/download/v0.2.0/setu-walkthrough.webm) is included with the release.

## Run locally

Requirements: Python 3.12 through [uv](https://docs.astral.sh/uv/), Node 22+, Git, and Docker Desktop with its Linux engine running. First setup downloads dependencies and model weights. Windows/CUDA is the measured development setup; the packaged CPU image is separately verified.

```powershell
uv sync --locked --extra dev
docker compose up -d db
uv run alembic upgrade head
uv run setu validate-data
uv run setu prepare
uv run setu seed
uv run setu serve
```

In a second terminal:

```powershell
cd web
npm ci
npm run dev
```

Open **http://127.0.0.1:5173/**. API: http://127.0.0.1:8765/docs. Port 8000 was already occupied on the development machine, so local API commands use 8765.

Example: `Tara: मेरा रिफंड कब आएगा?`, `Tara: mera refund kab aayega?`, or `Neer: dispatch ke baad shipping address change hoga?`.

## Reproduce experiments

```powershell
uv run setu train --steps 40
uv run setu benchmark --split dev
uv run setu benchmark --split test
uv run setu external --queries 100
uv run python scripts/compression_analysis.py
uv run python scripts/failure_analysis.py
uv run setu seed
```

The normal `prepare` setup only builds serving indexes and preserves published reports and selection. Explicit benchmark commands above intentionally regenerate research outputs; commit or copy historical evidence before starting a new experiment. Freeze development selection before opening the final test. Do not tune against the published test results. A new research iteration needs a fresh held-out set. External evaluation downloads roughly 100 MB compressed corpus data and keeps it in an ignored cache.

## Verify

```powershell
uv run ruff check src tests scripts
$env:SETU_TEST_DATABASE_URL='postgresql+psycopg://setu:setu_local_only@127.0.0.1:55432/setu'
uv run pytest
cd web
npm run build
npx playwright install chromium
npm test
```

Keep the local API running for browser tests. PostgreSQL tests create and drop uniquely named, explicitly qualified test schemas. Without `SETU_TEST_DATABASE_URL`, integration tests skip rather than silently reuse the application schema. CI configures a separate database.

## Container release

After migrating and seeding the local database as above:

```powershell
docker build -t setu:local .
docker compose --profile app up -d
uv run python scripts/verify_container.py
```

Open **http://127.0.0.1:8080/**. This serves built assets and a CPU API behind a same-origin gateway. It is loopback-bound by default. The first search may download/load a model; warm it before sharing a hosted deployment. See [operations](docs/OPERATIONS.md) for fresh database setup, credentials, limits and rollback.

## Boundaries and provenance

- The controlled policies are fictional and agent authored; human review is explicitly pending.
- External Romanisation is deterministic ITRANS, not a manually reviewed conversational benchmark.
- E5's published training mixture includes MIRACL training data. Other model contamination is unknown.
- Search returns source passages, not generated answers or calibrated confidence probabilities.
- Local GPU timings, CPU timings, ranking-only timings and total API timings are distinct.
- The public deployment interface is read-only; arbitrary file/URL ingestion and multi-tenant SaaS features are outside this release.
- Development used AI assistance. See [ownership and interview guide](docs/OWNERSHIP_GUIDE.md).

[Dataset card](docs/DATASET_CARD.md) · [Experiment card](docs/MODEL_CARD.md) · [Architecture](docs/ARCHITECTURE.md) · [Demo walkthrough](docs/DEMO.md)

## Attribution

EmbeddingNandi-150M: [FrontiersMind model card](https://huggingface.co/FrontiersMind/EmbeddingNandi-150M), Apache-2.0. E5: [model card and technical report](https://huggingface.co/intfloat/multilingual-e5-small). MIRACL: [topics/qrels](https://huggingface.co/datasets/miracl/miracl) and [Wikipedia-derived corpus](https://huggingface.co/datasets/miracl/miracl-corpus). Pinned revisions appear in artifacts. Third-party model weights and raw MIRACL data are not committed.
