# Ownership, AI assistance and interview preparation

Design, code, initial synthetic examples, experiments and documentation were developed with Codex assistance. The user selected the project goal and constraints and approved the design. No independent human dataset review is claimed. Git commits record real incremental work; they should not be described as weeks of unaided development.

Before presenting the project, reproduce a run, read the model prompts and metric code, review failure cases, and personally verify the Hindi examples you discuss. Explain what you understand and changed rather than claiming every line was written unaided.

## Questions to answer confidently

**Why retrieve passages instead of generating answers?** It isolates the research variable and reduces compute. Every output has an inspectable source. Answer generation would introduce a different evaluation problem.

**Why is Romanisation difficult?** The tokenizer and embedding model may see a distribution different from native script. This study observes a performance drop but does not isolate a causal mechanism. Mechanical ITRANS and casual Hinglish differ; do not conflate them.

**Why does truncation work at all?** Nandi's model card documents Matryoshka-trained prefix dimensions. We keep the supported vector prefix and normalize it again. This property is not assumed for E5.

**Why normalize after truncation?** Removing coordinates changes vector norms. Re-normalization makes dot products comparable as cosine similarity in the shortened space.

**What exactly is saved?** Raw vector bytes shrink linearly with dimension. Encoder weights and forward passes are unchanged. Full database size includes overhead, so do not quote the raw saving as total infrastructure saving.

**Why exact search?** A 160-passage demo or 3,342-passage study does not require ANN. Exact ranking avoids confounding embedding quality with approximate-index settings.

**Why are the confidence intervals grouped?** Script variants and repeated brands from one template are correlated. Resampling them independently would overstate the effective sample size. The external study resamples original query IDs.

**Did the adapter improve the model?** It improved a development metric slightly, but the synthetic final test is at ceiling. There is no demonstrated held-out benefit in this release. Training loss alone cannot establish one.

**Why did hybrid perform worse on development?** RRF gives rank influence to lexical hits that can be poor under script shift. A more complex retrieval stack does not automatically improve quality.

**What did release verification catch?** Low-contrast text and a PostgreSQL test-isolation mistake. Schema-qualified fixtures fixed the latter; a search path alone could reuse application tables after they existed.

**What would you do next?** Collect and independently review natural Hinglish queries, freeze a fresh test, expand candidates, compare matched sequence lengths, repeat seeds, and evaluate OOD behavior. Use measured evidence to choose the next intervention.

## A useful personal follow-up

Add 20 genuinely independently phrased queries, review their relevance, and write your own analysis of three failures. This produces material you can discuss from direct experience and should create a new dataset version rather than altering published test labels silently.
