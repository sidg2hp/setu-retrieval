# Verification evidence

Verified on 1 December 2026 before release review:

- Python: 35 tests pass, with real PostgreSQL integration enabled.
- Ruff: source, scripts and tests pass checks.
- TypeScript and Vite: production build succeeds.
- Chromium: four end-to-end tests pass, covering real Hindi search, comparison, error state, mobile overflow and automated WCAG A/AA across all three views.
- Screenshots: desktop, results, evaluation and 390 px mobile inspected.
- CUDA: both pinned encoders pass actual Hindi query smoke tests; hardware/timing evidence is saved.
- Training: one real 40-step adapter run completes; no held-out improvement claim is made.
- Deployment: non-root CPU image builds with compatible dependencies and performs real Hindi retrieval through its same-origin gateway with CSP.
- Reconstruction: a fresh Git clone and new PostgreSQL database pass migration, embedding reconstruction, seeding, all tests, fresh npm installation and frontend production build. The existing Python dependency environment and downloaded Hub weights are reused, explicitly recorded in `artifacts/reports/fresh-checkout.json`.
- Tracked-file scan: no private key/token patterns, model checkpoints, raw upstream gzip corpus or `.env` file are committed.

GitHub CI and independent review are recorded in the final release entry after completion. These checks establish the tested small deployment; they do not establish production-scale capacity or human-reviewed natural Hinglish performance.
