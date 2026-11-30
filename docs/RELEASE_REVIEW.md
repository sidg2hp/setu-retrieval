# Independent release review and correction record

A fresh senior reviewer inspected commit `29610fa` against the approved design, including model artifacts, source, deployment contracts and research claims. The review was read-only. It found no critical issue and six important correctness/reproducibility issues. The initial verdict was to hold release for corrections.

## Important findings corrected

1. **Index relabelling:** seed could accept adapted document vectors as frozen E5 because a partial contract matched the same base revision/dimension. Builder and ingestion now share one contract including model identity, adapter hash, normalization, input length, prepared prompt/text hash, corpus and document IDs. `test_seed_rejects_relabelled_or_incompatible_frozen_index` covers each mismatch.
2. **Storage units:** normalization rewrote `KB` into `kab`. Mixed-case unit tokens and numeric contexts, including Hindi digits and decimals, are preserved; ordinary `refund kb` still repairs. Five unit-regression cases failed before and pass after the correction.
3. **Comparison corpus:** independent E5/Nandi activation could compare BM25 from another corpus after rollback. Comparison requests now pin the primary result's corpus, and the UI refuses a mismatch. A real PostgreSQL regression creates two corpora and verifies the lexical result stays on the requested version.
4. **Leakage validation:** copying a training question into a different test template was accepted. Validation now checks canonicalized query text, family split and semantic-template split, and runs before training. The copied uppercase/punctuation variant regression failed before correction. This detects defined canonical duplicates; it does not claim automatic detection of every semantic paraphrase.
5. **Setup overwrote evidence:** ordinary setup invoked a research benchmark and overwrote published results/selection. A dedicated `prepare` command builds serving indexes without writing research evidence. Its regression preserves sentinel published files, and fresh reconstruction now asserts all historical report hashes stay unchanged.
6. **Stale normalized cache:** changing the spelling intervention retained cached vectors keyed only by original queries. The identity now hashes actual prepared strings and prompt role. The regression changes the intervention and verifies the returned embedding changes rather than reusing stale data.

The failing regressions were observed before implementation and passed in a 48-test suite after the correction pass. Browser checks cover the explicit corpus binding as well. Fresh reconstruction and the final CPU image are reverified after these changes. This is author verification of the corrections, not an invented second independent approval.

## Minor gaps deferred

- Controlled summaries aggregate by script, not additionally by domain.
- The compression study measures raw vector bytes but does not quantify full artifact/database storage overhead.

These remain explicit scope gaps. Published storage claims are restricted to raw vectors, and no unmeasured total-storage saving is asserted.

## Review boundaries

The reviewer did not judge natural Hinglish generalization or human annotation quality because this release explicitly excludes those claims. They did not rerun training or deployments or perform destructive database checks in the read-only review. Actual execution evidence is recorded separately in the verification artifacts.
