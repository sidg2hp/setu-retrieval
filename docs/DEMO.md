# Three-minute demonstration

Use the running local workbench at http://127.0.0.1:5173/ or the CPU packaged release at http://127.0.0.1:8080/. Prewarm the selected model before recording; do not edit timings to imply a cold start is warm.

## 0:00–0:40 — Problem and live search

Explain that script and spelling changes can disrupt retrieval. Search `Tara: मेरा रिफंड कब आएगा?` using Nandi. Open the first returned passage, show the actual policy source, and identify the model/corpus IDs. It is a fictional support corpus; say so.

## 0:40–1:10 — Same meaning, different writing

Search `Tara: mera refund kab aayega?` and `Tara: refund kb milega?`. Enable BM25 comparison. Explain that the two lists use different ranking methods and raw score magnitudes are not comparable. Do not promise every variant always returns the same ranking.

## 1:10–2:10 — Research evidence

Open Evaluation and select MIRACL Hindi. Explain the 100 original queries and 3,342 qrels-derived candidates. Show Nandi-768 versus Nandi-128 and the raw storage chart. State native Recall@5 changes from about 72.3% to 68.8%, with wide paired uncertainty. The 83.3% saving applies to raw vectors, not model memory or end-to-end compute.

Point out the large ITRANS degradation and the fact that ITRANS is mechanical, not natural Hinglish. E5 performs better on native Recall@5 in this particular sample; do not hide that result.

## 2:10–2:40 — What did not work

Open the controlled development/test views. Explain the synthetic test ceiling. The 40-step adapter slightly improves development but demonstrates no held-out test advantage. Link the observed failure analysis and explain what a fresh natural-query collection would resolve.

## 2:40–3:00 — Engineering

Show the mobile layout, versioned PostgreSQL index, model pinning, one-slot concurrency, migrations, tests and container verification. End on a concise statement of what you learned and the next experiment you would run.

## Visual evidence

![Live search](screenshots/search-results.png)

![Measured evaluation](screenshots/evaluation.png)

![Mobile layout](screenshots/search-mobile.png)

Screenshots come from actual browser sessions. `web/scripts/capture.mjs` reproduces them against the local API; no fictional results are used.

An [automated browser walkthrough](https://github.com/sidg2hp/setu-retrieval/releases/download/v0.1.0/setu-walkthrough.webm) shows actual Hindi search, spelling noise, same-corpus comparison and measured evaluation. Reproduce it with `node scripts/record-demo.mjs` from `web`. It is a scripted UI recording, without narration. Record a personally narrated version after rehearsing the actual findings.
