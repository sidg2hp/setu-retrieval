# Free Vercel research demo

The public portfolio deployment preserves the existing React interface and serves real Unicode BM25 retrieval on the 160 fixed fictional passages. Evaluation, Failure Explorer, efficiency results and review CSVs are packaged from the committed research artifacts without rerunning or changing the studies.

This deployment does **not** load Nandi/E5, run dense inference, use PostgreSQL, or perform model comparisons on new queries. Those methods remain disabled. A visible notice distinguishes the hosted lexical baseline from recorded model experiments. BM25 scores and rankings are checked against the original Python `rank_bm25.BM25Okapi` implementation for Hindi, Romanised, repeated-term and unknown-term queries.

From the repository root:

```text
npm --prefix web ci
npm run test:hosting
npm run build
```

`scripts/prepare-vercel.mjs` packages the public corpus and reports into an ignored deployment bundle and verifies corpus identity against the published development report. `api/router.mjs` provides bounded, read-only serverless endpoints. No database credentials or model API keys are needed.

The full CPU/PostgreSQL architecture remains available through the original Docker/Compose workflow in [HOSTING.md](HOSTING.md). Persistent full-model hosting requires a suitable external host; this Vercel release does not claim to provision one. Search queries are sent to Vercel for lexical ranking, and the application does not write them to a database or application query log.
