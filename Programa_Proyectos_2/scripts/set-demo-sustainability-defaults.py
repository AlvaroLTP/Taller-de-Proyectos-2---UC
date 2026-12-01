"""Fill missing sustainability settings with explicitly labelled demonstration values."""
import argparse
import asyncio
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.core.config import settings
from app.core.database import create_database_engine
from app.models import Order, Route, SustainabilitySetting, Vehicle
from app.schemas.sustainability import SustainabilityConfig
from app.services.sustainability_defaults import with_demo_defaults


async def route_fingerprint(db):
    rows = (await db.execute(select(Route.id, Route.version, Route.total_distance_km, Route.emissions_kg_co2, Route.environmental_basis, Route.status).order_by(Route.id))).all()
    return hashlib.sha256(json.dumps([list(row) for row in rows], default=str, sort_keys=True).encode()).hexdigest()


async def main():
    engine = create_database_engine(settings.DATABASE_URL)
    committed = False
    try:
        factory = async_sessionmaker(engine, expire_on_commit=False)
        async with factory() as db:
            async with db.begin():
                before = await route_fingerprint(db)
                counts = [await db.scalar(select(func.count()).select_from(model)) for model in (Route, Order)]
                row = (await db.execute(select(SustainabilitySetting).where(SustainabilitySetting.id == 1).with_for_update())).scalar_one_or_none()
                current = SustainabilityConfig.model_validate(row.data) if row else SustainabilityConfig()
                vehicles = (await db.execute(select(Vehicle))).scalars().all()
                updated = with_demo_defaults(current, vehicles)
                if row is None:
                    row = SustainabilitySetting(id=1)
                    db.add(row)
                row.data = updated.model_dump(mode="json")
                await db.flush()
                if await route_fingerprint(db) != before or counts != [await db.scalar(select(func.count()).select_from(model)) for model in (Route, Order)]:
                    raise RuntimeError("Unexpected change to orders or routes")
            committed = True
        async with factory() as db:
            saved = await db.get(SustainabilitySetting, 1)
            if SustainabilityConfig.model_validate(saved.data) != updated or await route_fingerprint(db) != before:
                raise RuntimeError("Persistence verification failed")
        receipt = {
            "committed": True, "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "demonstration_data": True,
            "existing_configured_values_preserved": True,
            "orders_and_routes_preserved": True,
            "route_snapshots_sha256": before,
            "fuel_prices_pen_per_l": {k: v.value for k, v in updated.fuel_prices_pen_per_l.items()},
            "maintenance_pen_per_km": updated.maintenance_pen_per_km.value,
            "additional_pen_per_route": updated.additional_pen_per_route.value,
            "route_emission_limit_kg": updated.route_emission_limit_kg.value,
        }
        (ROOT / "docs/SOSTENIBILIDAD_PREDETERMINADOS_APLICADOS.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt))
    except Exception as exc:
        print(json.dumps({"committed": committed, "error_type": type(exc).__name__}))
        return 1
    finally:
        await engine.dispose()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", required=True)
    parser.parse_args()
    raise SystemExit(asyncio.run(main()))
