# Casual-style diagnostics and actual PostgreSQL costs

This extension adds inspectable evidence rather than claiming a model breakthrough. All new questions were AI authored and all relevance labels remain human-unreviewed. The original v0.1 reports and checksum manifest are unchanged.

## Frozen diagnostic protocol

`data/challenge` contains 80 questions over 20 known policy intents, plus six out-of-scope cases. Ten intents (40 questions) are development and ten are test. An intent's four phrasings stay together. Brandless questions label all four equivalent brand policies as relevant, so Recall@5 can be fractional. The existing corpus and older experiment results were known when authoring this set; it is neither an independent domain test nor natural-user evidence.

Query, corpus and protocol hashes were frozen at commit `a7f12fe` before inference. The committed evaluator at `c80d69f` reproduced the quality results with a clean source tree; artifacts record the SHA and UTC timestamp. The protocol predeclares Nandi-128, conservative spelling repair and RRF of original/repaired rankings as selection candidates. Mean development Recall@5 selects, preferring the simpler method on ties. Test requires a matching stored development selection. BM25, E5 and supported Nandi dimensions remain secondary diagnostic comparisons.

## Results

| Method | Development Recall@5 | Test Recall@5 |
|---|---:|---:|
| BM25 | 82.5% | 95.0% |
| E5-small 384d | 96.25% | 98.75% |
| Nandi 768d | 98.125% | 100.0% |
| Nandi 512d | 98.75% | 100.0% |
| Nandi 256d | 98.75% | 97.5% |
| Nandi 128d | 98.125% | 97.5% |
| Nandi 128d + repair | 98.125% | 97.5% |
| Nandi original/repair RRF | 98.125% | 97.5% |

Repair and fusion changed no per-query Recall@5 outcomes versus Nandi-128 on either split. Nandi-128 remains the development-selected intervention candidate; this experiment does not change the live model choice. Normalization was applied to the intended spelling variants, but this narrow repair added no measured recall value. It is not evidence that all normalization approaches fail.

Relative to Nandi-768, Nandi-128 loses one test question and ties on 39. The mean difference is -2.5 percentage points. Reversing the recorded paired 768-versus-128 interval yields [-7.5, 0.0] points for 128-versus-768. Ten intent groups make this uncertain and narrow in scope. The file contains all paired deltas and 1,000-resample grouped intervals. These are exploratory comparisons on a small authored corpus, not proof that a dimension is universally best.

No-answer cases are never assigned Recall@5 = 0 or 1. They have no positives and are reported only as retrieved neighbours. The system currently has no calibrated confidence or abstention mechanism. A similarity score is not a correctness probability.

## Three observed failures to inspect

1. **Compact Nandi: remote-area delivery.** `Tara: door ke pin code me 8 se 12 working days lagenge?` retrieves the temporary-login-lock policy first at 128d and 256d; the relevant remote-delivery passage is absent from the top five. The 768d/512d runs recover it. Both policies contain durations, but these observations do not isolate why the encoder placed them together. A future development experiment could test controlled quantity/wording changes on new queries; do not tune against this test example.
2. **BM25: debited payment without an order.** `Tara: paisa kat gya order nahi bana report kb kru?` ranks duplicate payment first and misses the labelled debited-payment passage in its top five. Lexical matching and overlapping payment vocabulary are plausible contributors, not experimentally established causes. The dense runs recover the labelled policy here.
3. **E5: brandless express delivery.** `Can I pay for express shipping to a remote location?` retrieves a shipping-address policy first and only two of the four equivalent relevant remote-delivery passages in its top five. Recall@5 is 0.5 rather than a binary failure. The distinction matters: inspect retrieved passages and all positives before attributing a wrong answer.

These are measured examples selected for diagnosis, not a representative sample or human-written analysis. Review the full original passages in Failure Explorer, then record your own interpretation separately.

## Actual PostgreSQL footprint

The study inserts the same 160 real Nandi document vectors into dimension-specific temporary PostgreSQL tables with a text primary key. No ANN index is added. All temporary tables are dropped by transaction completion; the live application's tables/index activations are untouched.

| Dimension | Raw vectors | Table incl. TOAST/auxiliary forks | Primary index | Total relation | SQL p50 / p95 |
|---|---:|---:|---:|---:|---:|
| 768 | 480 KiB | 720 KiB | 16 KiB | 736 KiB | 2.89 / 4.94 ms |
| 512 | 320 KiB | 512 KiB | 16 KiB | 528 KiB | 1.56 / 2.52 ms |
| 256 | 160 KiB | 216 KiB | 16 KiB | 232 KiB | 1.58 / 2.62 ms |
| 128 | 80 KiB | 128 KiB | 16 KiB | 144 KiB | 0.83 / 1.82 ms |

Raw vectors shrink 83.3%; the measured temporary relation total shrinks about 80.4%. This is not the total application database footprint. TOAST/page allocation and primary-index overhead explain why physical size does not scale exactly with vector dimension. Timings are 40 warm exact SELECTs per dimension using cached, pre-serialized query vectors and include client result transfer. Encoding is excluded. The local Windows client queries the Linux PostgreSQL container; full server versions are in the report. Small-sample timing variation does not establish a production or end-to-end speedup.

## Reproduce without overwriting evidence

First prepare corpus-bound indexes and migrate the local database as in the README. Then choose a new directory:

```powershell
uv run setu challenge-study dev --output work/my-v02-run
uv run setu challenge-study test --output work/my-v02-run
uv run setu efficiency --output work/my-v02-run/efficiency.json
uv run setu challenge-review
uv run python scripts/verify_challenge.py
uv run python scripts/artifact_manifest.py --check
uv run python scripts/artifact_manifest.py --scope v02 --check
```

The CLI refuses to overwrite existing measured outputs. Query embedding caches bind prepared text, model revision, role, normalization and shape. `verify_challenge.py` recomputes all summary metrics and paired intervals from 688 saved query/method rankings and validates identities. CI checks both manifests and this consistency check without downloading models.

## What remains external

The review export includes source text and blank confirmation/reviewer fields. Copy it before annotating; real text/label changes require a new dataset version and fresh test freeze. No generated review is counted as human evidence. Human-authored independent questions, human label review, additional seeds and larger-corpus replication remain future work.

A persistent-host Compose recipe is in `HOSTING.md`. Syntax and TLS configuration are locally validated; no remote host, domain, paid plan or permanent URL has been provisioned. The existing tunnel remains dependent on the laptop being awake.
