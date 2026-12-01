"""Read-only database-side baseline for initial application loading (excludes HTTP/Auth)."""
import argparse
import asyncio
import json
import statistics
import sys
from pathlib import Path
from time import perf_counter
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))

from sqlalchemy.ext.asyncio import async_sessionmaker

from app.api.routes import clients, drivers, notifications, orders, parameters, routes, sustainability, vehicles
from app.api.routes.bootstrap import ALL_RESOURCES, load_resources
from app.core.config import settings
from app.core.database import create_database_engine
from app.core.security import CurrentUser


async def run(iterations, output):
    engine = create_database_engine(settings.DATABASE_URL)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    actor = CurrentUser(id=UUID(int=0), role="admin")
    loaders = {
        "vehicles": vehicles.list_records, "drivers": drivers.list_records,
        "clients": clients.list_records, "orders": orders.list_records,
        "routes": routes.list_routes, "notifications": notifications.list_notifications,
    }

    async def single(key):
        async with factory() as db:
            if key == "parameters":
                return await parameters.get_params(db)
            if key == "metrics":
                return await sustainability.metrics(sustainability.period_query(scope="all"), actor, db)
            return await loaders[key](actor, db)

    async def legacy():
        return await asyncio.gather(*(single(key) for key in [*loaders, "parameters", "metrics"]))

    async def batched():
        async with factory() as db:
            return await load_resources(db, actor, ALL_RESOURCES)

    result = {"read_only": True, "excludes_http_and_auth": True, "iterations": iterations, "legacy_ms": [], "batch_ms": []}
    try:
        for _ in range(iterations):
            for name, operation in (("legacy", legacy), ("batch", batched)):
                started = perf_counter()
                await operation()
                result[f"{name}_ms"].append(round((perf_counter() - started) * 1000, 2))
        result["legacy_median_ms"] = statistics.median(result["legacy_ms"])
        result["batch_median_ms"] = statistics.median(result["batch_ms"])
        (ROOT / output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result))
    except Exception as exc:
        print(json.dumps({"error_type": type(exc).__name__}))
        return 1
    finally:
        await engine.dispose()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=3, choices=range(1, 6))
    parser.add_argument("--output", default="docs/RENDIMIENTO_CARGA_BASE.json")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.iterations, args.output)))
