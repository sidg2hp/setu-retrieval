# Verification evidence

## v0.2 extension

- 58 Python tests passed with the actual PostgreSQL integration variable set. Temporary storage measurements create only transaction-scoped relations and their cleanup was verified.
- Ten browser tests passed, including four-view axe coverage, mobile explorer accessibility, actual Hindi search, filters, no-answer diagnostics and missing-study responses.
- TypeScript/Vite production build passed; updated desktop/mobile screenshots were visually inspected.
- All 688 committed diagnostic query/method pairs were checked against frozen inputs, and ranking metrics, grouped intervals and development selection were independently recomputed by the consistency script.
- Historical 16-artifact and new 5-artifact manifests passed separately. Historical reports remain unchanged.
- A fresh read-only reviewer found no Critical, Important or Minor issues in the v0.2 changes, independently checked the manifests and all query/method pairs, and ran nine focused tests. The reviewer's DB test skipped because that shell lacked the integration variable; author verification ran it against PostgreSQL.
- Hosted Compose syntax and Caddy configuration validation passed locally. Public DNS, certificate issuance and an independent remote host have not been provisioned or verified. Human review remains pending.
- Initial v0.2 CI caught a test-order dependency: the efficiency fixture had assumed pgvector's extension was already enabled by a different fixture. It now initializes the extension in its designated test database. The failure was reproduced in a newly created disposable database before the correction, and that same fresh-database scenario passed afterwards.

The historical release verification below remains the record for v0.1.

Verified on 1 December 2026 before release review:

- Python: 48 tests pass, with real PostgreSQL integration enabled, including release-review regressions.
- Ruff: source, scripts and tests pass checks.
- TypeScript and Vite: production build succeeds.
- Chromium: four end-to-end tests pass, covering real Hindi search, comparison, error state, mobile overflow and automated WCAG A/AA across all three views.
- Screenshots: desktop, results, evaluation and 390 px mobile inspected.
- CUDA: both pinned encoders pass actual Hindi query smoke tests; hardware/timing evidence is saved.
- Training: one real 40-step adapter run completes; no held-out improvement claim is made.
- Deployment: non-root CPU image builds with compatible dependencies and performs real Hindi retrieval through its same-origin gateway with CSP.
- Reconstruction: a fresh Git clone and new PostgreSQL database pass migration, serving-index reconstruction, seeding, all 48 tests, fresh npm installation and frontend production build. All published report hashes remain unchanged. The existing Python dependency environment and downloaded Hub weights are reused, explicitly recorded in `artifacts/reports/fresh-checkout.json`.
- Tracked-file scan: no private key/token patterns, model checkpoints, raw upstream gzip corpus or `.env` file are committed.
- Research artifact integrity: `scripts/artifact_manifest.py --check` verifies SHA-256 values with portable LF text normalization; CI enforces the manifest.

Independent review found six important issues and no critical issues. The correction record is in `RELEASE_REVIEW.md`; fixes are author-verified with regressions, not represented as a second review. GitHub Python/database and frontend CI passed at [run 46491908111](https://github.com/sidg2hp/setu-retrieval/actions/runs/46491908111). These checks establish the tested small deployment; they do not establish production-scale capacity or human-reviewed natural Hinglish performance.
