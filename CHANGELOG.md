# Changelog

## 0.2.0 — 1 December 2026

- Added 80 frozen AI-authored casual-style diagnostic questions and six separate no-answer cases, with intent-disjoint development/test splits and pending human-review export.
- Ran a development-selected Nandi spelling-repair/fusion experiment; neither intervention improved per-query Recall@5, so the simpler baseline was retained.
- Added a Failure Explorer showing original questions, provisional expected passages, actual ranked sources, compression regressions, filters and uncertainty.
- Measured PostgreSQL temporary-table storage including TOAST/primary indexes and warm exact SQL latency; preserved all v0.1 research evidence.
- Added independent manifests and metric-consistency checks for the new artifacts, mobile/accessibility regressions, and a validated persistent-host TLS recipe. Remote hosting and actual human review remain external requirements.

## 0.1.1 — 1 December 2026

- Refined the workbench with a forest navigation rail, larger typography, bilingual artwork and clearer search/source layouts.
- Improved mobile navigation, query clearing, draft persistence and pending/error/index-unavailable states.
- Made evaluation highlights visible without color and retained explicit uncertainty and protocol limitations.
- Updated screenshots and the walkthrough; verified eight browser checks, including accessibility and real Hindi retrieval.

## 0.1.0 — 1 December 2026

- Added a live Hindi-English source-search workbench and PostgreSQL/pgvector API.
- Added 160 fictional bilingual passages, five script/query variants and explicit pending-review provenance.
- Compared BM25, E5, normalization, hybrid ranking, a small LoRA adapter and supported Nandi dimensions.
- Added a pinned 100-query MIRACL Hindi candidate-pool study with mechanical ITRANS and paired compression intervals.
- Recorded synthetic ceiling effects, ten external failures and hardware/HTTP timing boundaries.
- Added schema migrations, non-root CPU image, same-origin gateway, typed frontend and automated browser/accessibility checks.

The release remains research software for a small single-workspace deployment. It does not claim a general Hinglish benchmark, production-scale capacity, an independent human-reviewed authored dataset, or a new foundation model.
