"""Apply only the additive route-origin migration; never populate coordinates."""
import asyncio
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))
from app.core.config import settings
from app.core.database import create_database_engine


async def main():
    migration = ROOT / "Frontend/supabase/migrations/20261129020000_route_origin.sql"
    content = migration.read_text(encoding="utf-8")
    engine = create_database_engine(settings.DATABASE_URL)
    committed = False
    try:
        async with engine.connect() as connection:
            driver = (await connection.get_raw_connection()).driver_connection
            async with driver.transaction():
                await driver.execute("SET LOCAL lock_timeout='5s'; SET LOCAL statement_timeout='60s'")
                tables = ("orders", "routes", "parameters")
                before = {table: await driver.fetchval(f"SELECT count(*) FROM public.{table}") for table in tables}
                # Fixed, additive DDL only. No data changes or permission changes.
                await driver.execute("ALTER TABLE public.parameters ADD COLUMN IF NOT EXISTS depot jsonb")
                column = await driver.fetchrow("SELECT data_type, is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name='parameters' AND column_name='depot'")
                after = {table: await driver.fetchval(f"SELECT count(*) FROM public.{table}") for table in tables}
                if before != after or not column or column["data_type"] != "jsonb" or column["is_nullable"] != "YES":
                    raise RuntimeError("Unexpected schema or record counts")
            committed = True
            receipt = {
                "committed": True, "migration": migration.name,
                "sha256": hashlib.sha256(content.encode()).hexdigest(),
                "created_at": datetime.now(timezone.utc).isoformat(),
                "counts_before": before, "counts_after": after,
                "origin_coordinates_populated": False, "permissions_changed": False,
            }
            (ROOT / "docs/SPRINT_4_ORIGEN_HABILITADO.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(receipt))
    except Exception as exc:
        print(json.dumps({"committed": committed, "error_type": type(exc).__name__, "sqlstate": getattr(exc, "sqlstate", None)}))
        return 1
    finally:
        await engine.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
