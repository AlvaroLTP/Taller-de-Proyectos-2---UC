"""Audit PostgreSQL metadata and data integrity in a read-only transaction.

Never applies migrations, queries personal field values, or prints connection URLs.
Run with Backend/.venv/Scripts/python.exe from the repository root.
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Backend"))

from sqlalchemy import text

from app.core.config import settings
from app.core.database import create_database_engine


async def main():
    engine = None
    try:
        engine = create_database_engine(settings.DATABASE_URL)
        async with engine.connect() as connection:
            await connection.execute(text("SET TRANSACTION READ ONLY"))
            queries = {
                "tables": "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name",
                "extensions": "SELECT extname FROM pg_extension ORDER BY extname",
                "routes_columns": "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='routes' ORDER BY column_name",
                "permissions": "SELECT c.relname AS table_name, c.relrowsecurity AS rls, has_table_privilege('anon',c.oid,'SELECT') AS anon_read, has_table_privilege('authenticated',c.oid,'INSERT,UPDATE,DELETE') AS authenticated_write FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND c.relkind='r' ORDER BY c.relname",
                "constraints": "SELECT conrelid::regclass::text AS table_name, conname, convalidated FROM pg_constraint WHERE connamespace='public'::regnamespace ORDER BY conrelid::regclass::text, conname",
                "policies": "SELECT tablename, policyname, roles, cmd, qual, with_check FROM pg_policies WHERE schemaname='public' ORDER BY tablename, policyname",
            }
            result = {"connected": True}
            for name, sql in queries.items():
                rows = await connection.execute(text(sql))
                result[name] = rows.scalars().all() if name in ("tables", "extensions", "routes_columns") else [dict(row) for row in rows.mappings()]
            duplicates = {}
            for table, column in [
                ("vehicles", "code"), ("vehicles", "plate"), ("vehicles", "driver_id"),
                ("drivers", "dni"), ("drivers", "license"), ("drivers", "vehicle_id"),
                ("orders", "code"), ("routes", "code"),
            ]:
                # Identifiers are a fixed allowlist; no user input enters SQL.
                sql = f"SELECT count(*) FROM (SELECT {column} FROM public.{table} WHERE {column} IS NOT NULL GROUP BY {column} HAVING count(*) > 1) duplicated"
                duplicates[f"{table}.{column}"] = (await connection.execute(text(sql))).scalar_one()
            result["duplicate_groups"] = duplicates
            orphans = {}
            for table, field, target in [
                ("routes", "driver_id", "drivers"), ("routes", "vehicle_id", "vehicles"),
                ("orders", "client_id", "clients"), ("orders", "driver_id", "drivers"),
                ("vehicles", "driver_id", "drivers"), ("drivers", "vehicle_id", "vehicles"),
            ]:
                sql = f"SELECT count(*) FROM public.{table} src LEFT JOIN public.{target} dst ON src.{field}=dst.id WHERE src.{field} IS NOT NULL AND dst.id IS NULL"
                orphans[f"{table}.{field}"] = (await connection.execute(text(sql))).scalar_one()
            orphans["orders.route_id"] = (await connection.execute(text("SELECT count(*) FROM public.orders o LEFT JOIN public.routes r ON o.route_id::text=r.id::text WHERE o.route_id IS NOT NULL AND r.id IS NULL"))).scalar_one()
            result["orphaned_assignments"] = orphans
            await connection.rollback()
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"connected": False, "error_type": type(exc).__name__}))
        return 1
    finally:
        if engine is not None:
            await engine.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
