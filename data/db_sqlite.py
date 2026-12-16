"""
Trevo Digital — Motor SQLite3 Embarcado (71 Tabelas 4FN) & Factory de Repositório
Executa o DDL oficial data/schema/schema_4fn.sql com PRAGMA foreign_keys = ON
e sincroniza a carga inicial a partir de data/seed.json sem servidor externo.
"""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from data.repository import LocalJsonRepository
from data.seed_builder import build_seed_data

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SQLITE_PATH = ROOT / "data" / "trevo_digital.db"
DEFAULT_DDL_PATH = ROOT / "data" / "schema" / "schema_4fn.sql"
DEFAULT_SEED_PATH = ROOT / "data" / "seed.json"
DEFAULT_DICT_PATH = ROOT / "data" / "schema" / "data_dictionary_4fn.json"


def init_sqlite_4fn(
    db_path: Path | str = DEFAULT_SQLITE_PATH,
    ddl_path: Path | str = DEFAULT_DDL_PATH,
    seed_path: Path | str = DEFAULT_SEED_PATH,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Cria e popula o banco SQLite local com todas as 71 tabelas em 4FN."""
    db_p = Path(db_path)
    if overwrite and db_p.exists():
        db_p.unlink()
    db_p.parent.mkdir(parents=True, exist_ok=True)

    ddl_sql = Path(ddl_path).read_text(encoding="utf-8")
    seed = (
        json.loads(Path(seed_path).read_text(encoding="utf-8"))
        if Path(seed_path).exists()
        else build_seed_data()
    )
    dict_def = json.loads(Path(DEFAULT_DICT_PATH).read_text(encoding="utf-8"))
    table_order = [t["name"] for t in dict_def["tables"]]

    conn = sqlite3.connect(db_p)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        already_seeded = False
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='pais';")
        if cur.fetchone() is not None:
            already_seeded = True

        if not already_seeded:
            conn.executescript(ddl_sql)
            # Defer FK check during bulk seed insertion (e.g. categoria self-ref / ordem)
            conn.execute("PRAGMA foreign_keys = OFF;")
            for tbl_name in table_order:
                rows = seed.get(tbl_name, [])
                if not rows:
                    continue
                cols = list(rows[0].keys())
                placeholders = ", ".join(["?"] * len(cols))
                col_list = ", ".join(cols)
                sql = f"INSERT INTO {tbl_name} ({col_list}) VALUES ({placeholders});"
                values = [tuple(r[c] for c in cols) for r in rows]
                conn.executemany(sql, values)
            conn.commit()
            conn.execute("PRAGMA foreign_keys = ON;")

        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        table_count = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
        ).fetchone()[0]
        return {
            "db_path": str(db_p),
            "table_count": int(table_count),
            "fk_violations": len(fk_violations),
        }
    finally:
        conn.close()


def get_repository() -> LocalJsonRepository:
    """Factory central de acesso a dados respeitando TREVO_STORAGE."""
    store_path = Path(os.getenv("TREVO_STORE_PATH", str(ROOT / "data" / "store.json")))
    if os.getenv("TREVO_STORAGE", "json").lower() == "sqlite":
        init_sqlite_4fn(os.getenv("TREVO_SQLITE_PATH", str(DEFAULT_SQLITE_PATH)))
    return LocalJsonRepository(store_path=store_path)
