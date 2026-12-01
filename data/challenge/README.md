# Casual-style diagnostic v1

80 AI-authored questions over 20 existing fictional policy intents; four variants per intent. Six additional out-of-scope cases have no relevant document and are excluded from relevance metrics. These are not collected user utterances, independently authored human questions or human-reviewed labels.

The policy corpus is the original 160-passage collection. Ten intents are development and ten are test. All wordings of each intent stay together. Some test intents appeared in the older synthetic experiments, and the author has read the corpus: this is a fresh diagnostic query set, not an independently held-out domain benchmark. Brandless queries label all four equivalent brand policies; brand-specific questions label that brand's passage.

`freeze.json` records query, protocol and corpus hashes before model execution. Selection compares Nandi-128, its existing conservative spelling-repair intervention, and RRF of original/repaired Nandi rankings. Development mean Recall@5 selects; listed order prefers the simpler method on ties. All predeclared configurations remain reported on test, explicitly as secondary comparisons. No test-driven retuning is permitted within this version.

The query variants are manually composed by an AI assistant, not mechanical ITRANS. The word 'casual-style' describes the intended phrasing, not established naturalness. Negation, timing, quantities and ambiguity are represented, but linguistic quality and relevance require actual human review.

Export a review sheet with `uv run setu challenge-review`. Expected source text is included; confirmation/reviewer fields start blank. Changed text or labels require a new version and new freeze. A real review must identify who reviewed what; the export never grants human-reviewed status.
