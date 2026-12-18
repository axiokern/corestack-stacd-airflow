#!/usr/bin/env python3
"""Configure the local-compute root datasets in the STACD SQLite database.

This script is intended to run inside the STACD/Airflow image, where the
image-provided ``db_operations`` and ``models`` modules are available.
It updates the generated TODO rows in place so STACD's version-ordered root
lookup cannot select an older placeholder row.
"""

import argparse
import sys
from pathlib import Path


DEFAULT_DB = "/opt/airflow/stacd/database/stacd_database.db"
DEFAULT_DB_MODULE_DIR = "/opt/airflow/stacd/database"
DEFAULT_ADMIN_ASSET = (
    "/core-stack-backend/data/admin-boundary/input/soi_tehsil.geojson"
)
DEFAULT_MWS_ASSET = (
    "/core-stack-backend/data/base_layers/static_layers/mws/"
    "Microwatershed_v2_with_details.geojson"
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default=DEFAULT_DB)
    parser.add_argument("--db-module-dir", default=DEFAULT_DB_MODULE_DIR)
    parser.add_argument("--admin-asset", default=DEFAULT_ADMIN_ASSET)
    parser.add_argument("--mws-asset", default=DEFAULT_MWS_ASSET)
    parser.add_argument("--scope", default="pan_india")
    return parser.parse_args()


def configure_root(db, model, dataset_type_id, asset_id, scope):
    rows = (
        db.session.query(model)
        .filter_by(dataset_type_id=dataset_type_id, is_root_dataset=True)
        .order_by(model.instance_id.asc())
        .all()
    )

    matching = next((row for row in rows if row.asset_id == asset_id), None)
    placeholder = next(
        (
            row
            for row in rows
            if row.asset_id == "TODO_FILL_ASSET_ID"
            or row.scope_metadata == "TODO_FILL_REGION"
        ),
        None,
    )
    target = matching or placeholder or (rows[0] if rows else None)

    if target is None:
        target = db.register_root_dataset(
            dataset_type_id=dataset_type_id,
            asset_id=asset_id,
            scope_metadata=scope,
            meta_info={"source": "persistent Core Stack host data directory"},
        )
    else:
        target.asset_id = asset_id
        target.scope_metadata = scope
        target.meta_info = {
            **(target.meta_info or {}),
            "source": "persistent Core Stack host data directory",
        }
        db.session.commit()

    print(
        f"Configured {dataset_type_id}: instance={target.instance_id}, "
        f"asset={target.asset_id}, scope={target.scope_metadata}"
    )


def main():
    args = parse_args()
    database = Path(args.database)
    if not database.is_file():
        raise SystemExit(f"STACD database does not exist: {database}")
    if "TODO_FILL" in args.admin_asset or "TODO_FILL" in args.mws_asset:
        raise SystemExit("Refusing to configure placeholder asset IDs")

    sys.path.insert(0, args.db_module_dir)
    from db_operations import STACDDatabase
    from models import DatasetInstance

    db = STACDDatabase(str(database))
    try:
        configure_root(
            db,
            DatasetInstance,
            "Admin_Boundary_Asset",
            args.admin_asset,
            args.scope,
        )
        configure_root(
            db,
            DatasetInstance,
            "MWS_Boundaries",
            args.mws_asset,
            args.scope,
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
