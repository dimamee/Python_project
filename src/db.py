"""DuckDB helpers: build the analytical database and run queries from sql/*.sql."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "bank.duckdb"
SQL_DIR = ROOT / "sql"


def connect(db_path: Path = DB_PATH) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(db_path))


def load_table(con: duckdb.DuckDBPyConnection, name: str, df: pd.DataFrame) -> None:
    """Create (or replace) a table from a pandas DataFrame."""
    con.register("tmp_df", df)
    con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM tmp_df")
    con.unregister("tmp_df")


def run_sql_file(con: duckdb.DuckDBPyConnection, file_name: str,
                 params: dict | None = None) -> pd.DataFrame:
    """Run one query stored in sql/<file_name> and return the result.

    params fills named parameters like $lgd inside the query.
    """
    query = (SQL_DIR / file_name).read_text(encoding="utf-8")
    return con.execute(query, params or {}).df()
