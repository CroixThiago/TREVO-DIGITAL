"""
Trevo Digital — Bootstrap do Ambiente de Desenvolvimento (Partindo do Dado)
Inicializa .env, store.json (JSON Local 4FN) e trevo_digital.db (SQLite 4FN),
validando integridade referencial das 71 tabelas em ambos os motores.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.db_sqlite import init_sqlite_4fn  # noqa: E402
from data.repository import LocalJsonRepository  # noqa: E402
from data.seed_builder import write_seed_file  # noqa: E402


def main() -> int:
    env_file = ROOT / ".env"
    env_example = ROOT / ".env.example"
    if not env_file.exists() and env_example.exists():
        shutil.copyfile(env_example, env_file)
        print("[ENV] Created .env from .env.example")

    seed_path = write_seed_file()
    print(f"[SEED] Refreshed {seed_path.relative_to(ROOT)}")

    repo = LocalJsonRepository()
    json_errors = repo.validate_integrity()
    if json_errors:
        print(f"[ERROR] JSON 4FN integrity errors: {json_errors}")
        return 1
    print("[JSON] LocalJsonRepository validated (71 tables, 0 FK/PK errors)")

    sql_info = init_sqlite_4fn(overwrite=True)
    print(
        f"[SQLITE] Built {Path(sql_info['db_path']).relative_to(ROOT)} "
        f"({sql_info['table_count']} tables, {sql_info['fk_violations']} FK violations)"
    )
    if sql_info["table_count"] != 71 or sql_info["fk_violations"] != 0:
        return 1

    print("[DONE] Development data environment ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
