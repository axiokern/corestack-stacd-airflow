#!/usr/bin/env bash
set -euo pipefail

AIRFLOW_BIN="/opt/airflow/venv/bin/airflow"

echo "[airflow-init] Running Airflow database migrations..."
"${AIRFLOW_BIN}" db migrate

ADMIN_USER="${AIRFLOW_ADMIN_USER:-admin}"
ADMIN_PASSWORD="${AIRFLOW_ADMIN_PASSWORD:-}"
ADMIN_EMAIL="${AIRFLOW_ADMIN_EMAIL:-admin@example.com}"
ADMIN_FIRSTNAME="${AIRFLOW_ADMIN_FIRSTNAME:-CoreStack}"
ADMIN_LASTNAME="${AIRFLOW_ADMIN_LASTNAME:-Admin}"

if [ -n "${ADMIN_PASSWORD}" ]; then
  if "${AIRFLOW_BIN}" users list 2>/dev/null | awk '{print $2}' | grep -qx "${ADMIN_USER}"; then
    echo "[airflow-init] Admin user '${ADMIN_USER}' already exists; skipping creation."
  else
    echo "[airflow-init] Creating Airflow admin user '${ADMIN_USER}'..."
    "${AIRFLOW_BIN}" users create \
      --username "${ADMIN_USER}" \
      --password "${ADMIN_PASSWORD}" \
      --firstname "${ADMIN_FIRSTNAME}" \
      --lastname "${ADMIN_LASTNAME}" \
      --role Admin \
      --email "${ADMIN_EMAIL}"
  fi
else
  echo "[airflow-init] AIRFLOW_ADMIN_PASSWORD is empty; skipping admin user creation."
fi

echo "[airflow-init] Initialization complete."
