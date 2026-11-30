# Setu execution ledger

Plan: docs/superpowers/plans/2026-11-30-setu.md

User approved DESIGN.md on 30 November 2026 and authorized autonomous system setup. Work runs inline in a fresh dedicated repository on codex/setu; no existing checkout is modified.

Ruling: use a fresh repository as the isolated workspace because the starting folder had no repository. No linked worktree is needed.
Ruling: use Python 3.12 rather than the machine's default 3.15 for ML wheel compatibility.
Ruling: user approval of the full design/64-checkpoint roadmap authorizes its implementation; the task-level checklist refines it without reopening scope.

Environment: RTX 3050 Laptop, 6 GB; driver 581.86; about 1.5 GB occupied at first probe. Python 3.12 installed through uv. Docker was manually paused; resumed through its dashboard with user authorization.

## Phase status

- Phase 0: complete. Both pinned encoders passed actual CUDA Hindi query smoke tests; hardware report saved.
- Phase 1: complete as explicitly provisional data. 160 passages, 800 variants, 40 template groups. Actual hash splits: 520 train / 180 dev / 100 test queries. Review import/export implemented; human review pending.
- Phase 2: complete. BM25, E5, normalized E5, hybrid, Nandi and four supported dimensions measured.
- Phase 3: complete first seed. LoRA 40 steps, 28.6 seconds, 626 MiB peak tensor allocation. Development E5 Recall@5 98.33%, adapted 99.44%; final synthetic test ceiling for all methods. External 100-query MIRACL candidate-pool evaluation completed separately.
- Phase 4: complete initial integration. Persistent model/corpus-bound pgvector indexes, migrations, read-only API, bounded input and serialized inference. Real PostgreSQL integration verified.
- Phase 5: complete. Four Chromium tests pass, including automated three-view WCAG A/AA checks; desktop/mobile screenshots inspected.
- Phase 6: complete initial release verification. Non-root CPU image, gateway search, model/corpus persistence and fresh clone/database reconstruction pass. Fresh reconstruction reused the pinned Python environment/Hub cache, rebuilt embeddings and frontend dependencies, and applied migrations to a new database.
- Phase 7: portfolio documentation complete. Final independent review and GitHub CI remain before release publication.

Ruling: semantic templates are the bootstrap unit, stronger than individual brand/family resampling because four brands reuse each template.
Ruling: add a pinned, independently reported MIRACL Hindi candidate-pool study because the synthetic collection has ceiling effects. Mechanical ITRANS is labelled explicitly; no natural Hinglish claim.
Ruling: use port 8765 because 8000 belongs to an existing user process; it was not stopped or modified.
Ruling: execute checkpoints in coherent dependency order, not exact numeric order; preserve the substantive commit minimum without padding.

Verification so far: 34 Python tests passed against real PostgreSQL; Ruff checks passed after formatting; TypeScript/Vite production build passed; 3 browser e2e tests passed. Automated accessibility check exposed low-contrast secondary text; a correction is being verified.

Release verification update: 35 Python tests pass, including new CLI and explicitly schema-qualified PostgreSQL integration; 4 browser tests pass. Fresh reconstruction passed all seven command stages in 92.5 seconds, including all 35 tests. Git history exceeds the requested 60 substantive commits.

Ruling: CPU release uses a pinned export of the runtime graph, with official CPU PyTorch installed separately; GPU-only packages are excluded. This avoids unnecessary CUDA downloads in CPU hosting and CI.
Ruling: readiness checks metadata/database state, while model warm-up is explicit. The measured CPU first inference took 36.9 seconds including load/download; documentation does not promise immediate cold inference.
Regression fixed: test schemas now use explicit SQLAlchemy schema translation. Search-path-only reflection had reused public application tables after seeding. Removed only test-created fixture model/index rows, kept the original application data, and verified the isolated tests pass.

Final review: fresh reviewer on 29610fa found no critical issue and six important issues. All accepted; details and correction regressions are in docs/RELEASE_REVIEW.md. Correction suite: 48 tests passed with actual PostgreSQL integration. Corrected fresh reconstruction passes and preserves all published evidence. GitHub Python/database and frontend CI pass on 177ed09. Public repository: https://github.com/sidg2hp/setu-retrieval.
Final: fixed incomplete seed metadata contract — model/adapter/preprocessing/length mismatch regressions RED→GREEN.
Final: fixed KB unit corruption — five mixed-script quantity/unit regressions RED→GREEN.
Final: fixed cross-corpus BM25 comparison — actual PostgreSQL two-corpus regression RED→GREEN; frontend pins and checks corpus ID.
Final: fixed cross-split copied-query acceptance — canonical duplicate regression RED→GREEN; family/template checks and pre-training validation added.
Final: fixed setup overwriting published evidence — dedicated prepare path preserves report files; normal setup and reconstruction updated.
Final: fixed stale normalization cache — intervention-change output regression RED→GREEN; cache hashes actual prepared strings and role.
Final: minor (deferred): controlled summaries omit additional domain breakdown; script slices remain measured.
Final: minor (deferred): full artifact/database storage overhead not measured; claims remain restricted to raw vector bytes.
Final: Ruling: natural Hinglish generalization and human annotation quality remain outside verified claims — no new human evidence was supplied — cost if misread is overgeneralizing a mechanical/synthetic study.
Final: Ruling: independent review remains read-only; author tests verify fixes and execution — no second reviewer approval is invented — cost is the normal limitation of author-verified corrections.

## Human review status

No dataset has yet been human reviewed. Agent-authored examples must remain labelled provisional until reviewed. Final test is not used for method selection.
