# Operations

For the v0.2 diagnostic protocol, reproduction commands and actual storage/timing scope, see `V02_STUDY.md`. Normal serving setup includes its committed artifacts; it does not need to rerun the study. The Failure Explorer uses read-only `/api/v1/studies/challenge` and `/api/v1/studies/efficiency` endpoints, with a CSV review download. Missing artifacts return explicit 503 responses. See `HOSTING.md` for a separately validated persistent-host recipe; a remote server is not automatically provisioned.

## Supported release shape

One workspace, a fixed synthetic demonstration corpus, read-only HTTP API, one inference slot and PostgreSQL exact search. Verified development: Windows 11, Python 3.12.13, PyTorch 2.11.0+cu128, RTX 3050 Laptop 6 GB. Verified container: Linux CPU, non-root UID 10001, PyTorch 2.11.0+cpu, built static frontend and Nginx gateway.

The image uses a separately exported CPU runtime list derived from uv.lock. CUDA-only packages are excluded. `uv pip check` verifies the installed CPU graph. GPU research uses the full locked uv environment. Model revisions, package locks and report hashes are committed; upstream raw corpus and weights are excluded.

## Start on a new machine

1. Install uv, Node 22+ and Docker Desktop. Start its Linux engine.
2. Run `uv sync --locked --extra dev` from the repository.
3. Start `docker compose up -d db` and wait for database health.
4. Apply `uv run alembic upgrade head`.
5. Run `uv run setu prepare` to produce real corpus-bound serving indexes without overwriting published reports or selection. First setup downloads model weights.
6. Run `uv run setu seed` to ingest documents, full E5 embeddings, Nandi-128 embeddings and existing reports. It rejects missing or mismatched artifacts.
7. Run `uv run setu serve`; in a second terminal run `npm ci` and `npm run dev` in `web`.

The static demo reports are committed historical artifacts. Normal setup preserves them. An explicitly requested new development benchmark overwrites research outputs and may not include an adapter until it has been reproduced; preserve prior evidence first. The live index is bound to model identity, adapter hash, preprocessing/prompt hash, normalization, input length, dimension and corpus revision.

## CPU container deployment

After migrations and seed, run `docker build -t setu:local .` and `docker compose --profile app up -d`. The gateway is at http://127.0.0.1:8080/. The database uses a named persistent volume. Container app and gateway have no direct externally bound app port.

Warm Nandi by sending an initial example search, or run `uv run python scripts/verify_container.py`. Readiness checks index/database metadata; it does not promise all model weights are memory-resident. The first CPU search in the measured container included download/load and took about 36.9 seconds. The frontend timeout is 60 seconds; provision and warm model caches before public use.

For an actually remote deployment, set a unique database password in the environment, put TLS at the hosting edge, choose an appropriate hostname, preserve the gateway limits, and set `SETU_PROCESSING_MODE=hosted`. Do not describe hosted inference as browser-local or offline. This release is loopback-bound and does not automatically expose any public service.

The included password is a local development default, not a secret or a remote-deployment credential. Do not expose PostgreSQL publicly. Keep one API worker unless the model residency and concurrency design are changed and measured.

## Health and errors

`/health/live` confirms process liveness. `/health/ready` checks database/active indexes. 422 indicates invalid input, 413 a large body, 429 an occupied inference slot or edge limit, and 503 an unavailable method/dependency. An error never silently changes the requested model.

No raw queries are logged by routine application logging. Uvicorn access logging is disabled in the provided commands and image; gateway access logging is disabled. Do not enable request-body tracing on a deployment with private queries.

## Database and model changes

Apply migrations before serving a new schema. Corpus content changes create a new hash. Build every embedding for the new model/corpus combination before activation. The previous complete version remains stored. Activating an earlier complete model/corpus pair is the rollback mechanism; no weights or corpus are deleted by activation.

Use migrations for production changes, not `Store.initialize()`, which exists for isolated integration fixtures. Avoid database-volume removal commands when retaining data. `docker compose stop` stops services without deleting the volume.

## Verification

Run Python tests with `SETU_TEST_DATABASE_URL` pointing to an authorized test database; fixtures qualify isolated schemas and remove only their own UUID schemas. CI uses a separate database. Run frontend build and Playwright tests with the local API on 8765 and Vite on 5173. Automated axe checks cover three views, but do not replace manual keyboard/screen-reader review.

Use `scripts/profile_api.py` for local warm HTTP timing, `scripts/hardware.py` for encoder/device measurements, and `scripts/verify_container.py` for the actual CPU image. Report exact device, sample count and timing scope. Four-request burst admission is not a sustained load benchmark.

## Backup and rollback

Back up PostgreSQL with pg_dump and store weights/artifact manifests separately. Restore to a separate database first and validate corpus/model IDs. Revert the application image and reactivate the previous complete index for rollback. A fresh database can be reconstructed from canonical data, pinned checkpoints and the seed process; verify reconstruction rather than assuming it.
