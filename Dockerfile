FROM saharshlaud/corestack-stacd-airflow:latest

ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG http_proxy
ARG https_proxy
ARG NO_PROXY
ARG no_proxy

# Install PostgreSQL driver for Airflow's metadata DB and remove any bundled
# SQLite metadata DB so Airflow always uses the configured Postgres backend.
RUN /opt/airflow/venv/bin/pip install --no-cache-dir psycopg2-binary \
    && rm -f /opt/airflow/airflow.db

# Bake in customized STACD scripts and the idempotent Airflow DB/admin init script.
COPY stacd/catalog_server.py /opt/airflow/stacd/catalog_server.py
COPY stacd/configure_root_datasets.py /opt/airflow/stacd/configure_root_datasets.py
COPY scripts/airflow-init.sh /opt/airflow/airflow-init.sh
RUN chmod +x /opt/airflow/airflow-init.sh

# Clean defaults: Postgres-ready LocalExecutor and no bundled example DAGs.
ENV AIRFLOW_HOME=/opt/airflow \
    AIRFLOW__CORE__EXECUTOR=LocalExecutor \
    AIRFLOW__CORE__LOAD_EXAMPLES=False \
    AIRFLOW__WEBSERVER__EXPOSE_CONFIG=False
