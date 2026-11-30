# Release checklist

- [x] Both pinned encoders pass real Hindi inference smoke tests on the target GPU.
- [x] Authored data has unique IDs, known relevance and semantic-template split checks.
- [x] Human review remains explicitly pending, with an unconfirmed review export.
- [x] Development selection is recorded before the controlled final test.
- [x] Controlled ceiling effects and external candidate-pool limitations are reported.
- [x] Actual adapter outcome, supported dimensions, paired intervals and failure cases are saved.
- [x] PostgreSQL migrations and complete-index activation are verified.
- [x] Request bounds, redacted errors, explicit overload and unavailable-method behavior are tested.
- [x] Desktop/mobile browser flows and three-view automated WCAG checks pass.
- [x] A non-root CPU image performs actual Hindi retrieval through the gateway.
- [x] Local GPU latency and concurrency behavior are measured with scope and sample counts.
- [x] Fresh-clone/fresh-database reconstruction report saved.
- [x] Independent whole-branch review completed and six important findings resolved with regression tests.
- [x] Final code checks pass: 48 Python tests, four browser tests, Ruff, TypeScript/build, fresh reconstruction and CPU deployment.
- [x] GitHub repository is public, substantive commit minimum is met, and Python/frontend CI pass.

Personal follow-up before submission: read the report, reproduce the demo and rehearse the ownership guide. The automated UI walkthrough is recorded; a personally narrated video and human query review are not claimed as completed work.
