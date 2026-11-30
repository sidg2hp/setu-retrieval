# Project submission draft

Use only after personally reviewing the repository and reproducing the demonstration. Replace the links with the actual published repository and, if recorded, demonstration. This draft is not sent automatically.

Subject: Research internship — Setu, script robustness and compact Indic retrieval

Hello FrontiersMind team,

I built Setu, a Hindi–English retrieval workbench and reproducible study around EmbeddingNandi-150M, multilingual E5-small and a lightweight adaptation experiment.

The question was whether smaller embeddings preserve retrieval equally across native Hindi and Romanised queries. On a separately reported 100-query MIRACL Hindi candidate-pool study, shrinking Nandi from 768 to 128 dimensions reduced raw vector storage by 83.3%, while native Recall@5 changed from 72.3% to 68.8%. The paired interval is wide, so I do not claim equivalence. Mechanical ITRANS queries also exposed a large distribution-shift gap; these are not natural Hinglish or official full-corpus MIRACL scores.

I also ran a 40-step E5 LoRA experiment on my RTX 3050 6 GB. It slightly improved controlled development recall, but the synthetic test reached a ceiling, so it did not establish a held-out benefit. That limitation and the observed failure cases are documented alongside the results.

The working system includes a responsive Hindi-capable frontend, FastAPI, PostgreSQL/pgvector, corpus/model version checks, migrations, explicit inference admission limits, browser/accessibility tests and a verified non-root CPU deployment. The code and initial synthetic data were developed with AI assistance; review status and provenance are explicit.

Repository: https://github.com/sidg2hp/setu-retrieval
Research report: https://github.com/sidg2hp/setu-retrieval/blob/v0.1.0/docs/RESEARCH.md
Demo walkthrough: https://github.com/sidg2hp/setu-retrieval/blob/v0.1.0/docs/DEMO.md

I would be interested in extending this into independently reviewed natural Hinglish evaluation and more rigorous efficiency experiments with your team.

Regards,
Siddhartha

## Transferable portfolio description

Setu is a full-stack retrieval and evaluation project investigating script shifts and embedding compression on a 6 GB GPU. It combines pinned open models, reproducible data/split protocols, explicit-negative adaptation, clustered uncertainty estimates, a versioned PostgreSQL vector store and a tested bilingual web interface. Its strongest evidence includes negative results and operational limitations rather than an unsupported accuracy claim.
