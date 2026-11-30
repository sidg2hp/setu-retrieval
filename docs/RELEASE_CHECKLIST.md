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
- [ ] Independent whole-branch review completed and important findings resolved.
- [ ] Final checks pass on the release revision.
- [ ] GitHub commit history and release links verified.

Personal follow-up before submission: read the report, reproduce the demo and rehearse the ownership guide. A narrated video and human query review are not fabricated as completed work.
