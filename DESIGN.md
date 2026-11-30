# Setu: Hindi-English Retrieval Under Script and Spelling Shift

Status: proposed design and execution roadmap for review; no implementation has started.

## 1. Decision and purpose

Build a local-first Hindi-English retrieval workbench, an openly documented evaluation set, and a resource/robustness study using FrontiersMind's published EmbeddingNandi-150M alongside E5-small. Show how retrieval changes when the same information need appears in English, Devanagari Hindi, Romanised Hindi, Hinglish, and noisy Hinglish, and when supported embedding dimensions shrink. Compare strong baselines and simple interventions before optional training. Publish measured outcomes, including failures.

Applicant constraints: intermediate-to-advanced Python/ML/LLM experience; fluent Hindi and English; RTX 3050 with 6 GB VRAM; Intel i5 12th generation; no paid compute assumed. Preferred application deadline: 1 December 2026 EOD IST. Fallback: 2 December 2026 EOD IST. These are release targets, not promises of a research improvement.

The submission must demonstrate research judgement, practical ML, and reliable product engineering. Its value for other internships comes from transferable retrieval, evaluation, deployment, database, and web engineering skills.

### Approaches considered

1. **Script-robust retrieval — recommended.** Small enough to evaluate and deploy, with a research question and visible product. Main risks: synthetic-data bias and a baseline that leaves little room for improvement.
2. **Efficient-attention reproduction.** Directly relevant to FrontiersMind's architecture work, but controlled training comparisons and debugging could exhaust the deadline.
3. **General multilingual document chatbot.** Easy to demonstrate, but a stronger submission needs evidence beyond an interface over existing models. Generation also adds compute and factuality work unrelated to the proposed research.

The recommendation is the author's design choice, based on the user's request to select the best project; it is not yet an approved implementation design.

## 2. Research question and contribution

Question: On a controlled Hindi-English support-document collection, does reducing EmbeddingNandi's vector dimension preserve retrieval equally across scripts and spelling variants, and which of normalization, hybrid retrieval, or lightweight encoder adaptation gives the best quality/resource trade-off?

Hypotheses: lower embedding dimensions may disproportionately affect difficult query variants; paired script variants and carefully selected hard negatives may improve Romanised/noisy-query retrieval without materially harming native Hindi or English. These are hypotheses, not results. A finding that compression preserves quality equally is useful too.

Contribution: a transparent small-domain benchmark, paired robustness analysis, inexpensive intervention comparison, and an operational local search system. Do not claim a new general-purpose architecture, a first-ever Hinglish retriever, or state-of-the-art performance. Prior work already studies Romanisation and code-mixed retrieval.

Demo example: compare `मेरा रिफंड कब आएगा?`, `mera refund kab aayega?`, `refund kb milega`, and an English equivalent. Retrieve supporting passages; show source and rank. Preserve a counterexample such as cancellation eligibility versus refund timing to demonstrate why meaning matters.

## 3. Scope and success criteria

Required release:

- A real locally running search API and responsive web workbench.
- English, Hindi, Romanised Hindi, Hinglish, and noisy Hinglish evaluation slices.
- BM25, frozen multilingual E5-small, and reciprocal-rank hybrid baselines.
- A normalization intervention and an EmbeddingNandi 768/512/256/128-dimension study, subject to a successful model smoke test; a time-boxed adaptation attempt follows if time permits.
- A reproducible benchmark runner, saved result provenance, error analysis, and measured hardware profile.
- PostgreSQL persistence, migrations, CI, meaningful integration tests, startup/run instructions, and an application-ready demonstration.
- At least 60 substantive commits; the roadmap defines 64. Commits are made as work happens, with real diffs and truthful timestamps. Do not rewrite history to imply weeks of work.

Engineering acceptance: reproducible fresh setup, valid migrations, deterministic corpus/split manifests, explicit API errors, bounded inference concurrency, no raw query logs by default, keyboard-accessible workbench, and a tested release path.

Research acceptance: all available required baselines evaluated on the same frozen corpus; supported dimension comparisons use identical prompts, corpus and precision; splits grouped by policy/intent family before variant generation; final test not used to tune configurations; paired confidence intervals; raw run artifacts. A positive improvement is not required to ship an honest study. If EmbeddingNandi cannot load, report its concrete incompatibility and retain the E5 script-robustness study as the reduced release.

Provisional improvement target, not a release claim: +5 absolute percentage points on noisy-query Recall@5 versus frozen E5, with no more than 2 points loss on English/native Hindi. If unmet, report it and ship the best development-selected method.

Non-goals: model pretraining, large decoder fine-tuning, a general chatbot, arbitrary PDF/OCR ingestion, speech, 13-language coverage, payments, multi-tenant SaaS, Kubernetes, and enterprise compliance certification. No authentication system is needed for a read-only public demo; admin writes remain disabled publicly.

## 4. Evaluation data and safeguards

### Controlled collection

Target 160 original fictional support policy/intent families across six familiar areas: deliveries, returns, subscriptions, accounts, payments, and product warranties. Use invented company rules clearly labelled fictional. Each family has one short canonical bilingual passage and distinct facts. Some passages deliberately overlap in vocabulary but differ in rules. All passages are searchable, including those attached to held-out query families; this is normal retrieval indexing, not training permission.

Create five query variants per family: English, native Hindi, Romanised Hindi, Hinglish, and noisy Hinglish. Target 800 labelled query/passage pairs. Keep all variants and near-duplicate policy templates in the same split. Proposed family split: 96 train, 32 development, 32 test. If grouping near-duplicates changes those counts, preserve group separation and record actual sizes.

The corpus is modest and synthetic. It is a controlled domain study and cannot establish broad production accuracy. No corpus text is represented as a real company's policy.

Generate drafts locally with authored templates and agent assistance; no paid generation API is required. Record provenance and transformation type. Deterministic typo operations must not silently change meaning. Negation, numbers, entities, and units need explicit checks. Test variants must not simply be copied training templates attached to new IDs.

### Human role

The user reviews the complete final test slice (target 160 variant queries), plus an independently written challenge slice of at least 20 new in-scope queries and 20 out-of-scope queries. Reserve roughly 1.5–2.5 hours of user time. The challenge questions should be written after reading policies without seeing training query formulations or model outputs. Record that a single bilingual reviewer was used; do not call the data independently expert annotated.

Agent-generated training/development queries remain explicitly marked. Never claim human review when it has not happened. If the user cannot complete review before the preferred deadline, label the set provisional and preserve that limitation in the report.

### External validation

Day-two extension: a bounded Hindi MIRACL development subset and manually checked Romanised versions. Preserve query/document IDs and retrieval candidate construction. MIRACL has Hindi data, but E5 used MIRACL training data, so this is an external domain check, not an uncontaminated new-model benchmark. A sampled candidate pool is reported as sampled-pool retrieval, never as the official full-corpus score. Check source licensing and redistribution terms before adding third-party text to Git.

### Metrics and selection

- Primary: Recall@5 and MRR@10; secondary: nDCG@10.
- Break down every score by query variant and relevant domain.
- Report paired degradation relative to English/native-script counterparts.
- Bootstrap confidence intervals by intent family, keeping variants together; 1,000 resamples with a recorded seed.
- Select the deployed method using development macro-average Recall@5, then noisy-slice score as tie-breaker. Do not optimize against final test.
- Relevance labels support multiple relevant passages if review finds them; metric code must not assume exactly one relevant ID.
- Publish at least ten representative failures, not just successful examples.
- OOD checks report the accepted/rejected counts and uncertainty. Similarity is not a calibrated probability. An optional low-match notice is a development-tuned heuristic and does not promise safe abstention.

## 5. Retrieval and adaptation design

Baseline model: `intfloat/multilingual-e5-small`. It is a retrieval-ready encoder with 384-dimensional embeddings and a 512-token input limit. Apply its required `query: ` and `passage: ` prefixes, correct attention-masked pooling, and L2 normalization. Pin the model revision and dependencies after a smoke test.

Index the short canonical passages identically for every comparable method. BM25 tokenization uses Unicode normalization and documented Hindi/Latin token handling. Dense vectors use PostgreSQL/pgvector exact cosine ranking for this small corpus; no approximate index is necessary. Hybrid retrieval uses reciprocal rank fusion, with fixed documented rank constant 60 and development-selected candidate depth from {10, 20, 50}. Missing hits and ties have deterministic handling.

Intervention A: conservative Unicode/whitespace normalization and a documented, bounded spelling-normalization lexicon derived only from training data. Avoid blanket Roman-to-Devanagari conversion of English words. This is the cheap intervention the learned approach must beat.

Intervention B: one small script-pair adaptation run. Start with a short FP16 forward/backward smoke test, max sequence length 128, microbatch 2, gradient accumulation, gradient checkpointing if supported, and a LoRA adapter over verified attention projection modules. Hardware suitability is an estimate until measured. Record peak allocated/reserved VRAM, throughput, wall time, and module names. Gradient accumulation does not increase the number of in-batch negatives: use explicit hard negatives.

Train a shared query/passage encoder using a contrastive objective with one positive and at least two negatives per query. Mine hard negatives only from training-family passages, excluding every known positive and reviewed ambiguous match. Native-script/Romanised variants of the same query must not become negatives for one another. Balance English/native-script queries with Romanised/noisy queries. Re-embed the entire corpus for each checkpoint; never query adapted embeddings against the old index.

Run one seed initially; a second seed is a fallback-day extension. Limit the initial adaptation attempt to 90 minutes including compatibility debugging; reduce sequence length or freeze more layers once, then stop if it remains infeasible. Publish the attempt rather than hiding it. Deployment can use the strongest measured non-trained method.

### FrontiersMind integration

Verified during design: the public EmbeddingNandi-150M model card is available under Apache-2.0 and documents native Hindi/Hinglish support, retrieval-specific prompts, 768-dimensional output, and supported Matryoshka dimensions 512, 256 and 128. This supersedes the older NandiBERT blog's coming-soon wording. Weight loading and runtime compatibility have not yet been tested locally.

Time-box initial integration to 45 minutes after the E5 vertical slice. Review and pin required custom code, download the checkpoint, lower max input length to 256 for the short corpus, and test its documented `encode_query`/`encode_document` prompts. Respect dtype capability on the actual GPU. Prefer the model card's tested dependency combination in an isolated environment if needed.

The mandatory experiment when the checkpoint works: encode once at 768 dimensions, then evaluate 768/512/256/128-dimensional prefixes with fresh L2 normalization at each size, for queries and corpus alike. Compare quality by script and raw vector bytes, actual artifact/database size, and exact similarity-ranking time. 128 dimensions requires one sixth of the raw FP32 vector bytes of 768 dimensions; this is an arithmetic storage expectation, not a measured total database reduction. Truncation does not shrink model weights or avoid the encoder forward pass, so do not claim encoder VRAM savings or sixfold end-to-end acceleration. At this corpus size, latency differences may be negligible; say so.

E5 is not assumed to support Matryoshka truncation. Compare its native 384-dimensional embeddings without treating arbitrary truncation as supported behavior. Do not use base NandiBERT as a drop-in embedding substitute. Keep E5 as an independent reproducibility baseline if custom model loading fails. Adapt E5 initially; adaptation of custom Nandi code is deferred unless feasibility is established cheaply.

## 6. System architecture and database

Browser (React + TypeScript + Vite) -> FastAPI service -> retrieval service -> PostgreSQL with pgvector. A separate CLI handles corpus ingestion, training, and evaluation. The API serves immutable evaluation artifacts and live search; it never runs training in a request handler.

Use Python, PyTorch, Transformers/Sentence Transformers, PEFT if supported, FastAPI, Pydantic, SQLAlchemy, Alembic, psycopg, rank-bm25, and PostgreSQL/pgvector. Frontend: React, TypeScript, Vite, a small accessible component layer, and a query cache library only if it simplifies asynchronous state. Lock actual versions after compatibility checks; do not assume every newest version works together.

Data tables:

- `corpus_versions(id, manifest_hash, created_at)`
- `documents(id, corpus_version_id, family_id, title, body, source_label, checksum)`
- `model_versions(id, model_id, revision, adapter_hash, embedding_dimension, config_json)`
- `embeddings(document_id, corpus_version_id, model_version_id, embedding_dimension, embedding vector)`
- `benchmark_versions(id, manifest_hash, schema_version, created_at)`
- `evaluation_runs(id, benchmark_version_id, corpus_version_id, model_version_id, git_sha, config_json, status, started_at, completed_at)`
- `metric_summaries(run_id, slice, metric, value, interval_json)`

Use pgvector's variable-dimension `vector` storage with a row check that `vector_dims(embedding) = embedding_dimension` and a composite foreign key tying model ID/dimension to model metadata. Every exact-search query filters the active model/dimension before cosine ranking; reject query-vector dimension mismatches before SQL execution. No ANN index is needed. Model-version identity includes truncation dimension and normalization policy. Use JSONL/Parquet artifacts for per-query research outputs instead of needlessly inserting every research row into application tables.

Document IDs are version-scoped; embedding foreign keys and uniqueness rules prevent cross-corpus/model mismatches. Ingestion is transactional and idempotent. Activate a model only after all its corpus embeddings exist. Keep a prior complete model available for rollback. BM25 snapshots and dense embeddings share the same corpus manifest.

Endpoints:

- `GET /health/live`: process health.
- `GET /health/ready`: database, active corpus, and model/index readiness.
- `POST /api/v1/search`: `{query, method, top_k}` with query length 1–1,000 characters, top_k 1–20, method enum; response includes ranked hits, source text, timing, corpus/model versions, and request ID.
- `GET /api/v1/methods`: only genuinely available methods.
- `GET /api/v1/benchmarks`: completed runs and measured aggregate slices.
- `GET /api/v1/benchmarks/{run_id}`: provenance and safe artifact references.

Normalize before checking for whitespace-only queries. No unrestricted path/URL input, remote fetch, file upload, database mutation, or arbitrary model selection through the public API. Single model loaded per worker; default one worker on 6 GB VRAM. Bounded inference concurrency, request size limits, explicit timeouts, rate limits at the deployment edge, same-origin access where possible, and explicit CORS otherwise. Parameterized SQL and non-root containers. No raw search queries in routine logs; request IDs, durations, method IDs, and error categories are sufficient.

Runtime model policy: one active encoder resident on GPU at a time. Cross-model comparisons execute sequentially through a locked model manager, unloading the previous encoder before GPU promotion. Include model-switch load time in API end-to-end timing; report warmed encoder latency separately. UI comparisons may take longer and must expose loading/error state. BM25 and hybrid share existing corpus artifacts. If model swapping is too slow for the public CPU deployment, expose one development-selected encoder plus BM25/hybrid for live queries, and keep cross-model comparisons in the clearly labelled benchmark view. Never substitute cached benchmark answers for an arbitrary live query.

Public mode is a read-only sample corpus. Local mode performs inference on the user's machine after initial model download. Do not describe a hosted deployment as offline or claim that text never leaves the browser. The UI must disclose which mode is active.

## 7. Product and visual design

Build a research workbench with three views: Search Lab, Evaluation, and Methodology. Avoid spending the deadline on a separate marketing landing page.

Visual direction: warm off-white canvas, charcoal text, one restrained teal accent, clear borders, generous spacing, and restrained motion. Use a locally served Devanagari-capable font such as Noto Sans Devanagari after checking redistribution terms; compatible Latin typography. No ornamental gradients or dashboard filler. Desktop split-panel layout, stacked mobile layout. Charts always have an accessible table and do not encode meaning through color alone.

Search Lab layout:

```text
Setu       Search Lab   Evaluation   Methodology       Local / Hosted
Search in Hindi, English, or Hinglish
[ mera refund kb aayega?                                  ] [Search]
Examples: Hindi | Romanised | Hinglish | Difficult case
[Frozen E5 / Hybrid / Adapted if available]  [Compare methods]
---------------------------------------------------------------
Ranked source passages                 Selected passage
1. Refund processing timeline          Source and full supporting text
2. Refund eligibility                  Method, index version, measured time
```

Comparison shows ranks and source passages side by side. No fabricated generated answers, attention visualizations, confidence percentages, or causality explanations. Frozen benchmark results are labelled separately from live query timings. A failed model request shows an error; any fallback method must be named explicitly.

Evaluation view: per-script metric table, paired degradation chart, quality/latency comparison, dataset sizes, and run provenance. Methodology view: data provenance, split logic, limitations, supported hardware, and reproduction instructions.

Keyboard support, visible focus, associated labels, adequate contrast, Hindi wrapping, reduced-motion support, loading/empty/error states, and mobile usability are required. Verify at approximately 390 px and 1440 px widths.

## 8. Phased execution and meaningful commit roadmap

Budget: approximately 16–20 focused build/review hours, plus unattended downloads/runs and the user's data review. Estimates depend on environment setup and training compatibility. Since planning started late on 30 November, 1 December is an aggressive target. Aim for a complete small release by then; use 2 December for measured extensions or blockers. Each phase has eight substantive checkpoints, for 64 commits. Each commit should contain its coherent implementation and the relevant validation, rather than empty or artificial commits.

### Phase 0 — feasibility and contracts (45–75 minutes; commits 01–08)

01. Record approved scope, research hypotheses, and release gates.
02. Establish Python/TypeScript workspace and reproducible dependency manifests.
03. Add formatting, static checks, and minimal CI.
04. Define corpus/query/relevance schemas with validation fixtures.
05. Implement deterministic family grouping and split-manifest checks.
06. Add pinned E5 download/load/inference smoke command.
07. Add CUDA/VRAM and CPU timing probe with a real saved measurement.
08. Define API contracts and an executable one-query vertical-slice check.

Gate: one real query returns a relevant seeded passage on the target machine; choose CPU fallback if CUDA is blocked. Do not spend hours repairing training before inference works.

### Phase 1 — corpus and evaluation foundation (2.5–3.5 hours; commits 09–16)

09. Add original bilingual corpus and provenance manifest.
10. Add English/native Hindi query pairs and family IDs.
11. Add Romanised Hindi and Hinglish variants with provenance.
12. Add bounded noise transformations with meaning-preservation fixtures.
13. Add reviewed hard cases and multiple-positive relevance support.
14. Add human-review export/import and explicit review status.
15. Implement Recall@5, MRR@10, and nDCG@10 with hand-calculated fixtures.
16. Freeze grouped splits and add duplicate/leakage validation.

Gate: valid corpus, reviewed or explicitly provisional test slice, no cross-split variants or near-duplicate template groups. User review can proceed while engineering continues.

### Phase 2 — retrieval baselines (1.5–2 hours; commits 17–24)

17. Implement documented Unicode-aware BM25 retrieval.
18. Implement correctly prefixed, pooled, normalized E5 encoding.
19. Add versioned offline embedding/index artifacts.
20. Implement deterministic dense retrieval and tie handling.
21. Add reciprocal rank fusion and candidate-depth configuration.
22. Add conservative normalization intervention and ablation flag.
23. Integrate pinned EmbeddingNandi query/document encoding or record the concrete smoke-test blocker.
24. Build resumable benchmark CLI and save comparable development baseline results.

Gate: comparable baseline runs on one frozen corpus. Keep final test results sealed until selection is fixed.

### Phase 3 — dimension study and bounded adaptation (2–3 hours; commits 25–32)

25. Implement supported dimension truncation and re-normalization with dimension-mismatch checks.
26. Save dimension-by-script development results, vector sizes, and measured ranking timings.
27. Build training triples, positive/ambiguous-negative exclusion, and script-balanced sampling.
28. Add verified adapter configuration and explicit-negative contrastive loss with a one-step smoke test.
29. Add checkpoint/resume, seeded configuration, false-negative masks, and memory logging.
30. Save bounded adaptation run artifacts or reproducible feasibility diagnostics.
31. Re-embed adapted corpus and compare normalization, dimension, and available adaptation ablations on development.
32. Freeze method selection and run final held-out evaluation with family-level intervals.

Gate: reproducible dimension/robustness experiment and honest method selection. Training is subordinate to the required measured study. If adaptation fails or is time-boxed out, commits 27–31 contain useful tested experiment tooling, diagnostics, and documented conclusions; never fake a trained checkpoint to meet the commit count.

### Phase 4 — durable backend (2–2.5 hours; commits 33–40)

33. Add PostgreSQL/pgvector development service and connection configuration.
34. Add initial Alembic migration and model/corpus/version constraints.
35. Implement transactional, idempotent corpus ingestion.
36. Add embedding ingestion and complete-index activation safeguards.
37. Implement typed search API with database-backed dense ranking.
38. Add method availability and benchmark artifact endpoints.
39. Add liveness/readiness, request IDs, redacted logs, and bounded inference.
40. Add real-database integration coverage for search, rollback, and invalid inputs.

Gate: a browser-independent API works against PostgreSQL, survives restart, and reports missing models/indexes correctly.

### Phase 5 — frontend workbench (2.5–3.5 hours; commits 41–48)

41. Establish tokens, local fonts, responsive shell, and navigation.
42. Implement accessible query form, example queries, and method selector.
43. Implement result list with sources and full passage inspection.
44. Implement truthful side-by-side method comparison.
45. Add evaluation tables and accessible charts from measured artifacts.
46. Add methodology/provenance and local/hosted-mode disclosure.
47. Complete keyboard, Hindi text wrapping, loading, empty, and error behavior.
48. Integrate real API and verify desktop/mobile end-to-end search.

Gate: no mock search results or invented chart numbers in release mode. Unavailable methods are visibly disabled with a reason.

### Phase 6 — release engineering and checks (1.5–2.5 hours; commits 49–56)

49. Add non-root app container builds and production frontend serving.
50. Add locked fresh-start scripts, migration/seed commands, and environment example.
51. Enforce request limits, deployment rate limits, and public read-only configuration.
52. Add realistic API concurrency/error checks and resource behavior report.
53. Add browser tests for Hindi, comparison, errors, and responsive layout.
54. Complete CI for lint/types/tests/build and database integration.
55. Measure warm/cold latency, memory, and corpus build time on named hardware.
56. Verify release from a clean checkout and document deployment/rollback behavior.

Gate: evidence for the actual supported setup. If Windows Docker/WSL is unavailable, use native PostgreSQL locally and verify container builds only in available CI; clearly record what was and was not tested.

### Phase 7 — portfolio and application (1–1.5 hours; commits 57–64)

57. Write README with problem, quick start, real screenshots, and results.
58. Write dataset card with provenance, license choices, and review limitations.
59. Write model/experiment card with hardware, training details, and failures.
60. Add reproducible tables/plots and research report.
61. Add architecture diagram, API examples, and operational boundaries.
62. Add demo script plus verified video/screenshot references.
63. Add release checklist, changelog, artifact checksums, and final verification record.
64. Add application/project brief connecting measured results to FrontiersMind and transferable skills.

Gate: tag a real release after checks; link the repository, demo or recording, and report. The application text cites only observed results. Sending email remains a separate explicitly requested action.

## 9. Deadline priorities and fallback-day scope

Preferred deadline release protects data/evaluation, working search, database persistence, usable UI, reproducibility, and honest findings. Cut extra charts, extra domains, a second training seed, and additional model baselines first. Do not sacrifice leakage checks or fabricate benchmark evidence to finish a feature.

The 60-commit requirement is accepted. A commit count alone does not establish quality; if a blocker prevents a meaningful checkpoint, resolve it or explicitly revise the release scope rather than padding Git history. Track `git rev-list --count` on the project branch and inspect commit subjects/diffs before release.

Fallback day is used for: completing an unfinished adaptation attempt or second seed if feasible; external MIRACL slice; resolving a FrontiersMind checkpoint compatibility blocker; CPU deployment profiling; accessibility corrections; and a cleaner recorded demo. No new major subsystem starts on the fallback day.

If public deployment is possible on an available host, deploy the read-only corpus and disclose hosted processing. No cloud account, billing approval, GPU hosting, or public model endpoint is assumed. A working local deployment plus a clear demo recording is the guaranteed packaging target, subject to environment verification; a live public URL is conditional on hosting availability.

## 10. Verification and evidence

Meaningful tests: hand-computed ranking metrics; split leakage and false negatives; E5 prefix/pooling behavior; changed model/index mismatch; idempotent ingestion; migration application; invalid/blank/oversized query handling; unavailable-model errors; database outage readiness; deterministic tie ranking; keyboard and mobile search; one end-to-end search using the actual model.

Record intended command families once the scaffolding fixes exact entry points: Python unit/integration tests, frontend type/lint/build, browser e2e tests, benchmark CLI, hardware probe, container build and fresh-start smoke. CI uses small fixtures; heavyweight runs are explicit commands with checked-in configurations and external result artifacts. Do not run the full benchmark automatically on every frontend commit.

Performance numbers are measured with warmups, sample counts, concurrency, corpus size, device, and batch size recorded. Distinguish model-only timings from API end-to-end timings, and local GPU from hosted CPU. Provisional UX target is warm single-query p95 below one second for the small corpus; it is not an observed result or a guarantee.

## 11. Sources checked during design

- FrontiersMind mission, research, and hiring: https://www.frontiersmind.ai/
- NandiBERT architecture, base-encoder limitations, and embedding model status: https://www.frontiersmind.ai/blog/nandibert/
- Current EmbeddingNandi retrieval prompts, dimensions, inference recipe and license: https://huggingface.co/FrontiersMind/EmbeddingNandi-150M
- E5 model dimensions, prefixes, pooling, context limit, and training data: https://huggingface.co/intfloat/multilingual-e5-small
- MIRACL languages, Hindi split sizes, qrels, and corpus distinction: https://huggingface.co/datasets/miracl/miracl
- Prior work discovery example, to examine during related-work write-up: https://arxiv.org/html/2511.22769v1

These sources establish relevance and starting assumptions. They do not prove the proposed improvement, memory budget, training duration, or production performance. Those require local measurements.

## 12. Approval boundary and builder discretion

Approve the design scope, data-review commitment, 64-checkpoint approach, and deadline priorities before implementation. Then produce the task-level implementation plan using the writing-plans workflow, grounded in this design. Builder may select compatible package versions, exact source filenames, font pairing, and hosting configuration within the specified boundaries. Any change to supported languages, research claims, data review status, public write access, or deployment privacy behavior must be made explicit.
