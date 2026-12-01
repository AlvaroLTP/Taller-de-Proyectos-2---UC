"""Compare batched PostgreSQL reads with existing scoped loaders; no data writes or Auth bypass endpoints."""
import asyncio
import json
import sys
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.api.routes import parameters
from app.api.routes.bootstrap import ALL_RESOURCES, LOADERS, BootstrapResponse, load_resources
from app.core.config import settings
from app.core.database import create_database_engine
from app.core.security import CurrentUser
from app.models import Driver, Order


def normalized(payload):
    data = BootstrapResponse.model_validate(payload).model_dump(mode="json")
    return {key: sorted(value, key=lambda row: row["id"]) if isinstance(value, list) else value for key, value in data.items()}


async def main():
    engine = create_database_engine(settings.DATABASE_URL)
    checks = []
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as db:
            driver_id = await db.scalar(select(Order.driver_id).where(Order.driver_id.is_not(None)).limit(1))
            driver_id = driver_id or await db.scalar(select(Driver.id).limit(1))
            actors = [CurrentUser(id=UUID(int=0), role=role) for role in ("admin", "operator")]
            if driver_id:
                actors.append(CurrentUser(id=UUID(int=0), role="driver", driver_id=driver_id))
            for actor in actors:
                legacy = {name: await loader(actor, db) for name, loader in LOADERS.items()}
                legacy["parameters"] = await parameters.get_params(db)
                batched = await load_resources(db, actor, ALL_RESOURCES)
                if normalized(legacy) != normalized(batched):
                    raise RuntimeError("Scoped read results differ")
                checks.append({"role": actor.role, "all_resources_equal": True, "counts": {key: len(value) for key, value in normalized(batched).items() if isinstance(value, list)}})
        result = {"read_only": True, "postgresql_batch_matches_scoped_reads": True, "checks": checks, "remote_authentication_tested": False}
        (ROOT / "docs/RENDIMIENTO_DATOS_Y_ROLES.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result))
    except Exception as exc:
        result = {"verified": False, "error_type": type(exc).__name__}
        if hasattr(exc, "errors"):
            result["validation"] = [{"loc": item["loc"], "type": item["type"]} for item in exc.errors()]
        print(json.dumps(result))
        return 1
    finally:
        await engine.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
