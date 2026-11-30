# Script robustness and compact retrieval: initial study

## Research question

Does supported embedding compression preserve Hindi retrieval equally across scripts, and can inexpensive adaptation or spelling repair improve a multilingual baseline?

This is a small empirical engineering study. It is not a state-of-the-art claim or a new general-purpose multilingual model.

## Protocol

Controlled collection: 160 bilingual fictional passages, 800 query variants and 40 semantic template groups. Group splits prevent a repeated template or its brand/script variants crossing train/development/test. Method selection uses development macro Recall@5, then noisy Recall@5 and a stable method-name tie break. Complete corpus embeddings are rebuilt for the adapted encoder. Raw metadata binds model revision, dimension, corpus hash, normalization and adapter hash.

The synthetic test has a ceiling effect and only five independent template groups. It is unsuitable as the principal evidence of model quality. Its limitations motivated a separately reported external study.

External collection: 100 MIRACL Hindi development queries sampled with seed 42; each evaluated in original Hindi and mechanical ITRANS. Candidates are the union of all 3,342 judged Hindi development passages. All known positives from the qrels are retained. Unjudged passages in this pool are treated as nonrelevant, as required by the qrels protocol; incomplete judgments remain a limitation. This is not official full-corpus MIRACL evaluation.

All frozen models use documented prompts, float32 inference, normalized vectors, and a 256-token limit. Nandi's supported dimensions are evaluated from the same full-size embeddings with re-normalization. E5 is evaluated at its native dimension, without unsupported prefix truncation.

## Results

| Model/configuration | Native Hindi Recall@5 | ITRANS Recall@5 | Native MRR@10 |
|---|---:|---:|---:|
| BM25 | .5457 | .0300 | .5044 |
| E5-small 384d | .7427 | .0120 | .6587 |
| Nandi 768d | .7228 | .2248 | .6922 |
| Nandi 512d | .7330 | .2328 | .6939 |
| Nandi 256d | .7155 | .2385 | .7118 |
| Nandi 128d | .6877 | .2048 | .6895 |

E5 has higher native Recall@5 in this sample; Nandi has higher native MRR@10 and substantially higher ITRANS retrieval. These metrics capture different ranking properties. Neither observation establishes superiority across all tasks or natural Hinglish.

The ITRANS shift produces a large drop for both dense models. Native Hindi questions and canonical Romanisation do not have equivalent input distributions. A natural, independently authored Hinglish evaluation is needed before interpreting this as conversational robustness.

### Compression

128d versus 768d native Recall@5 difference: −3.52 percentage points, paired 95% bootstrap interval approximately [−8.07, +0.73]. ITRANS difference: −2.00 points, interval [−5.00, +0.75]. Both resample original query IDs 1,000 times with seed 42. The sample does not rule out meaningful degradation; it cannot support an equivalence claim.

512d happens to improve native recall by about 1.02 points in this sample. Treat this as exploratory: several configurations were inspected and no multiple-comparison correction or independent replication was performed. The experiment does not establish that smaller embeddings are generally better.

Raw float32 vector storage for this pool scales exactly with dimension. 128d uses one sixth of 768d bytes. Database row overhead, indexes, metadata and model weights do not share that reduction. Encoder compute is unchanged.

### Adaptation and simpler alternatives

On controlled development queries: BM25 and hybrid macro Recall@5 .9111; frozen E5 and spelling-normalized E5 .9833; adapted E5 .9944; all supported Nandi dimensions 1.0. Hybrid fusion can hurt because lexical rankings can introduce poor candidates. Adding system complexity is not evidence of improvement.

Every method reaches controlled final-test Recall@5 1.0. Therefore no final-test adaptation benefit or robust cross-method ranking is established. The adapter's lower training loss and small development gain are diagnostic observations only.

## Operational evidence

Measured local GPU HTTP path: p50 112 ms, p95 193 ms over 20 warm requests, including encoder, database and serialization. A four-request burst returned one 200 and three explicit 429 responses with one inference slot. This confirms the admission policy, not broad load capacity.

The CPU image passed actual Hindi inference through its static frontend/API gateway. The first observed request included model download/load and took about 36.9 seconds. Warm GPU and first CPU timings are not comparable speed claims. Machine-readable reports retain sample counts and timing scopes.

## Failure analysis and next experiments

[Ten observed failures](FAILURE_ANALYSIS.md) are exported deterministically from external zero-recall cases, with original query IDs and attributed source titles. The exports do not fabricate causal explanations.

Next steps: collect independent natural Hinglish queries; review ambiguous multi-positive labels; expand the candidate corpus; match input lengths and precision across adaptation comparisons; run additional seeds; and evaluate OOD behavior with a genuinely held-out challenge set. Freeze a new test set before tuning again.

## Reproduction and evidence

Commands are in the README. `artifacts/reports/dev.json`, `test.json`, `external.json`, `compression-paired.json`, `training.json` and per-query files contain the measured evidence. Source dataset/model revisions and sampling seeds are recorded. Model weights and raw upstream corpus data are ignored in Git.
