# Persistent single-host deployment

The full-model demo uses a temporary tunnel to a laptop. The [free Vercel research demo](VERCEL_DEMO.md) independently serves lexical search and recorded studies; it does not host these models or PostgreSQL. This recipe is the prepared replacement for the full-model tunnel: one independent Linux Docker host, PostgreSQL/pgvector on a private container network, the existing bounded Nginx gateway, and Caddy for public TLS. It is not a claim that a remote server has been provisioned or verified. No paid resource or account has been created.

## Provisioning prerequisites

Choose an x86-64 Linux host with enough memory for both models and runtime overhead. At least 4 GiB RAM and 20 GiB free storage is a starting allocation, not a measured capacity guarantee. The local warm Nandi container alone used roughly 1 GiB. Actual CPU throughput must be verified on the selected host.

Point a domain's A/AAAA records at that host, install Docker/Compose, and allow public TCP 80/443. Keep PostgreSQL and application ports private. Caddy needs working DNS, reachable ports and persisted `/data` to obtain and renew certificates: [official automatic HTTPS requirements](https://caddyserver.com/docs/automatic-https). The recipe uses the [official Caddy image](https://hub.docker.com/_/caddy).

## Setup on the remote host

Clone this repository and checkout `main/setu`. Create an untracked `.env` in its root with:

```dotenv
SETU_DOMAIN=setu.your-domain.example
SETU_DB_PASSWORD=replace_with_a_unique_random_64_character_hex_string
```

Replace both values. A hex password avoids URI-escaping ambiguity in the database URL. For example, generate the password locally with `python -c "import secrets; print(secrets.token_hex(32))"`. Do not commit `.env`, paste it in logs or reuse the local development password.

Run these commands in order; stop if any fails:

```bash
docker compose -f compose.hosted.yaml config --quiet
docker compose -f compose.hosted.yaml build app
docker compose -f compose.hosted.yaml up -d db
docker compose -f compose.hosted.yaml run --rm app python -m alembic upgrade head
docker compose -f compose.hosted.yaml run --rm app python -m setu.cli prepare
docker compose -f compose.hosted.yaml run --rm app python -m setu.cli seed
docker compose -f compose.hosted.yaml up -d app gateway tls
```

Preparation downloads pinned model weights and encodes the fixed corpus. It can take several minutes on CPU. Named volumes retain weights, serving vectors, database contents and TLS state. It does not run training or overwrite historical research reports.

After startup, verify `https://YOUR_DOMAIN/health/ready`, a real Hindi search, the evaluation table, the Failure Explorer and its CSV download. Warm Nandi with an actual search before sharing. Verify both model switching and memory use before promising availability. Server hardware, DNS and public certificate issuance remain unverified until this runs on a real host.

The checked-in gateway provides a request-size limit and bounded search rate. One inference slot still limits the application; excess work receives 429. This remains a small public research demo, not a multi-user service with a demonstrated availability or capacity target.

## Maintenance

Back up PostgreSQL and retain the Caddy data volume. Avoid `down -v`, which deletes persistent volumes. After a new app build, recreate app and gateway together so Nginx resolves the current app container. See `OPERATIONS.md` for model/corpus rollback and backup procedures. The hosted Compose project uses separate volumes from the local development project.

## Local verification boundary

Compose syntax and Caddy configuration can be validated locally with placeholder configuration. Those checks do not provision a remote server, validate domain ownership, issue a public certificate or establish a permanent URL. Publishing independently requires hosting access and any applicable cost authorization.
