# Core Stack STAC-D & Airflow

Custom Airflow + STAC-D container image and Compose stack backed by a dedicated PostgreSQL 16 metadata database with `LocalExecutor` and bundled example DAGs disabled (`AIRFLOW__CORE__LOAD_EXAMPLES=False`).

## Container Image (GHCR)

Pushes to `main` automatically build and publish the image to GitHub Container Registry via [.github/workflows/publish-ghcr.yml](.github/workflows/publish-ghcr.yml):

- `ghcr.io/<owner>/corestack-stacd-airflow:latest`
- `ghcr.io/<owner>/corestack-stacd-airflow:sha-<commit>`

The image wraps `saharshlaud/corestack-stacd-airflow:latest` and adds:
- `psycopg2-binary` in `/opt/airflow/venv` for PostgreSQL support
- Removal of the bundled SQLite `airflow.db`
- `AIRFLOW__CORE__EXECUTOR=LocalExecutor` and `AIRFLOW__CORE__LOAD_EXAMPLES=False`
- Idempotent `/opt/airflow/airflow-init.sh` (runs `airflow db migrate` and creates the initial Admin user)
- Customized `stacd/catalog_server.py` and `stacd/configure_root_datasets.py`

## Quick Start

1. Copy `.env.example` to `.env` and set passwords/tokens:
   ```bash
   cp .env.example .env
   ```
2. Ensure the external Docker network `corestack-network` exists (created by `core-stack-backend`):
   ```bash
   docker network inspect corestack-network >/dev/null 2>&1 || docker network create corestack-network
   ```
3. Start the stack:
   ```bash
   docker compose up -d
   ```

On first startup, `airflow-postgres` initializes its volume, `airflow-init` runs `airflow db migrate` and creates the Admin user, and then `stacd-airflow`, `airflow-webserver`, and `airflow-scheduler` start.
