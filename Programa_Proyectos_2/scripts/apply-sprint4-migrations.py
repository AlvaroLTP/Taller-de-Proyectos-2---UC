"""Apply only the three reviewed Sprint 4 migrations in one transaction.

Requires --apply. Preserves records, validates constraints, and records a local
receipt without credentials. Does not run seeds or alter authentication accounts.
"""
import argparse
import asyncio
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))

from app.core.config import settings
from app.core.database import create_database_engine

MIGRATIONS = [
    "20261026150000_secure_api_access.sql",
    "20261026151000_data_constraints.sql",
    "20261129000000_sprint4_audit_and_sustainability.sql",
]
TABLES = ["clients", "drivers", "notifications", "orders", "parameters", "profiles", "routes", "vehicles"]
OPERATIONAL = [table for table in TABLES if table != "profiles"]


def migration_already_present(content, existing_names):
    required = set(re.findall(r"ADD CONSTRAINT\s+(\w+)", content, re.IGNORECASE))
    replaced = set(re.findall(r"DROP CONSTRAINT(?:\s+IF EXISTS)?\s+(\w+)", content, re.IGNORECASE))
    # A pre-existing FK deliberately dropped/recreated is not evidence of a
    # partially applied migration. Only newly introduced constraint names count.
    introduced = required - replaced
    present = introduced & existing_names
    if present and present != introduced:
        raise RuntimeError("Migración parcialmente aplicada; requiere revisión")
    return bool(introduced) and present == introduced


async def run():
    engine = create_database_engine(settings.DATABASE_URL)
    phase = "preflight"
    receipt = {"started_at": datetime.now(timezone.utc).isoformat(), "applied": [], "already_present": []}
    try:
        async with engine.connect() as connection:
            raw = await connection.get_raw_connection()
            driver = raw.driver_connection
            async with driver.transaction():
                await driver.execute("SET LOCAL lock_timeout='5s'; SET LOCAL statement_timeout='60s'")
                if not await driver.fetchval("SELECT pg_try_advisory_xact_lock(hashtext('ecologistica_sprint4_migrations'))"):
                    raise RuntimeError("Otra migración está en ejecución")
                trusted = await driver.fetchval("SELECT bool_and(pg_has_role(current_user,c.relowner,'USAGE') OR r.rolsuper OR r.rolbypassrls) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_roles r ON r.rolname=current_user WHERE n.nspname='public' AND c.relname=ANY($1::text[])", OPERATIONAL)
                if not trusted:
                    raise RuntimeError("El rol SQL del backend no puede acceder a tablas protegidas")
                before_counts = {table: await driver.fetchval(f'SELECT count(*) FROM public."{table}"') for table in TABLES}
                for table, column in [("vehicles", "code"), ("vehicles", "plate"), ("vehicles", "driver_id"), ("drivers", "dni"), ("drivers", "license"), ("drivers", "vehicle_id"), ("orders", "code"), ("routes", "code")]:
                    duplicated = await driver.fetchval(f'SELECT count(*) FROM (SELECT "{column}" FROM public."{table}" WHERE "{column}" IS NOT NULL GROUP BY "{column}" HAVING count(*)>1) d')
                    if duplicated:
                        raise RuntimeError(f"Duplicados en {table}.{column}; no se modificaron registros")
                orphaned = await driver.fetchval("SELECT count(*) FROM public.orders o LEFT JOIN public.routes r ON o.route_id::text=r.id::text WHERE o.route_id IS NOT NULL AND r.id IS NULL")
                if orphaned:
                    raise RuntimeError("Hay asignaciones de ruta inválidas; no se modificaron registros")
                receipt["row_counts_before"] = before_counts
                for name in MIGRATIONS:
                    phase = name
                    content = (ROOT / "Frontend/supabase/migrations" / name).read_text(encoding="utf-8-sig")
                    existing = set(await driver.fetch("SELECT conname FROM pg_constraint WHERE connamespace='public'::regnamespace"))
                    existing_names = {row[0] for row in existing}
                    if migration_already_present(content, existing_names):
                        receipt["already_present"].append(name)
                        continue
                    sql = re.sub(r"^(?:BEGIN|COMMIT);\s*$", "", content, flags=re.MULTILINE)
                    await driver.execute(sql)
                    receipt["applied"].append({"file": name, "sha256": hashlib.sha256(content.encode()).hexdigest()})
                phase = "validation"
                pending = await driver.fetch("SELECT c.relname, k.conname FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND NOT k.convalidated AND k.contype IN ('f','c') AND c.relname=ANY($1::text[])", TABLES + ["route_revisions", "sustainability_settings"])
                for table, constraint in pending:
                    if not re.fullmatch(r"[a-zA-Z0-9_]+", table + constraint):
                        raise RuntimeError("Identificador de restricción no admitido")
                    await driver.execute(f'ALTER TABLE public."{table}" VALIDATE CONSTRAINT "{constraint}"')
                forbidden = await driver.fetchval("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND c.relname=ANY($1::text[]) AND (has_table_privilege('anon',c.oid,'SELECT,INSERT,UPDATE,DELETE') OR has_table_privilege('authenticated',c.oid,'SELECT,INSERT,UPDATE,DELETE'))", OPERATIONAL + ["route_revisions", "sustainability_settings"])
                if forbidden:
                    raise RuntimeError("Persisten permisos de acceso directo no autorizados")
                after_counts = {table: await driver.fetchval(f'SELECT count(*) FROM public."{table}"') for table in TABLES}
                if after_counts != before_counts:
                    raise RuntimeError("Cambió la cantidad de registros durante la migración")
                receipt.update(row_counts_after=after_counts, validated_constraints=len(pending), direct_client_access=False)
            receipt.update(committed=True, finished_at=datetime.now(timezone.utc).isoformat())
        path = ROOT / "docs/SPRINT_4_MIGRACIONES_EJECUTADAS.json"
        path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt, ensure_ascii=True))
        return 0
    except Exception as exc:
        # Never print driver messages: they can contain personal values or URLs.
        detail = str(exc) if isinstance(exc, RuntimeError) else None
        print(json.dumps({"committed": False, "rolled_back": True, "phase": phase, "error_type": type(exc).__name__, "sqlstate": getattr(exc, "sqlstate", None), "constraint": getattr(exc, "constraint_name", None), "detail": detail}, ensure_ascii=True))
        return 1
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply the explicitly authorized migrations")
    if not parser.parse_args().apply:
        parser.error("Use scripts/check-sprint4-database.py for read-only inspection; --apply is required to migrate")
    raise SystemExit(asyncio.run(run()))
