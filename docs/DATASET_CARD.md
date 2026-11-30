# Controlled dataset card

Version: initial 160-passage collection; corpus SHA-256 is recorded in every benchmark artifact.

## Contents

160 original bilingual fictional support passages, made from 40 intent templates across four invented brands: Tara, Neer, Asha and Veda. Domains: returns, delivery, subscriptions, accounts, payments and warranties. Each passage has five query variants: English, native Hindi, Romanised Hindi, Hinglish and bounded spelling noise, for 800 examples.

These are invented support rules, not real company policies or financial/legal advice. Agent assistance authored the initial examples. **No human review has been claimed or completed.**

## Splitting and relevance

The SHA-256 of the semantic template key determines its split. Every fictional brand and every script variant from that template stays together. Actual distribution: 520 train, 180 development, 100 test query variants. The test has only five independent semantic template groups; its intervals are correspondingly weak.

Corpus passages remain searchable across splits, as in ordinary retrieval. Training pairs and mined negatives use training-family passages only. Relevance supports multiple passages, although the initial authored collection has one labelled passage per query. A reviewer can flag ambiguous additional positives before a new dataset version is frozen.

## Known weaknesses

The repeated brand templates are artificial, and explicit brand names make some discrimination lexical. Queries derive from authored templates and do not represent independent naturally collected questions. The synthetic test has a severe ceiling effect: every evaluated method reaches Recall@5 of 1.0. It cannot establish broad model quality or an adaptation improvement.

The spelling transformation uses bounded whole-token substitutions; negation, quantities and English words are preserved by the conservative normalization intervention. The transformation is not a model of all real typing behavior.

## Review workflow

Run `uv run setu review-export` to write `data/review-test.csv`. Review the complete original passage for each query, check meaning and relevance, and mark `human_confirmed=yes` only after an actual human check. The import function rejects missing IDs, duplicates, changed labels and unconfirmed rows. Changed query text or relevance requires a new explicit dataset version, rather than certifying a different example under the old ID.

An independently written natural-query and out-of-scope challenge set remains future work; it has not been fabricated or counted as complete. After viewing published test results, treat this set as diagnostic and collect a fresh test for future model selection.

## External collection

The separate MIRACL study samples 100 Hindi development query IDs with seed 42. Native queries retain source relevance annotations. Algorithmic ITRANS transformations are not human verified. The candidate pool is the union of all 3,342 judged Hindi development passages, not the full corpus. E5 training includes MIRACL training examples; contamination status for other checkpoints is unknown.

Dataset and corpus Hub cards label Apache-2.0. Raw Wikipedia-derived passages remain in ignored local cache; upstream attribution and underlying article terms remain relevant. The repository commits only the original controlled collection, code, metric outputs and a small attributed diagnostic sample of source titles/questions.

## Use

Suitable for understanding this experiment and testing its application boundaries. Unsuitable as evidence of general Hindi performance, a natural Hinglish population benchmark, or deployment safety. Original authored templates and code are released under the repository's MIT license; upstream data retains its own terms.
