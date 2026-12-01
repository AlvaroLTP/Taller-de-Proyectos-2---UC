"""Read-only validation of PostgreSQL rows against backend response contracts.

Does not authenticate as a browser user or modify application data.
Prints counts and validation locations only, never records or credentials.
"""
import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Backend"))

from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.core.config import settings
from app.core.database import create_database_engine
from app.models import Client, Driver, Order, Route, Vehicle
from app.schemas.client import ClientResponse
from app.schemas.driver import DriverResponse
from app.schemas.order import OrderResponse
from app.schemas.route import RouteResponse
from app.schemas.sustainability import ReportPeriod
from app.schemas.vehicle import VehicleResponse
from app.services.sustainability_service import SustainabilityService


async def main():
    engine = create_database_engine(settings.DATABASE_URL)
    results = {}
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            await session.execute(text("SET TRANSACTION READ ONLY"))
            for model, schema in [(Client, ClientResponse), (Driver, DriverResponse), (Vehicle, VehicleResponse), (Order, OrderResponse), (Route, RouteResponse)]:
                records = (await session.execute(select(model))).scalars().all()
                for record in records:
                    schema.model_validate(record).model_dump(mode="json")
                results[model.__tablename__] = {"valid_response_records": len(records)}
            end = datetime.now(timezone(timedelta(hours=-5))).date()
            period = ReportPeriod(start=end.replace(day=1), end=end, scope="all")
            report = await SustainabilityService(session).report(period, SimpleNamespace(role="admin"))
            json.dumps(report, allow_nan=False)
            results["environmental_report"] = {"valid": True, "routes_count": report["summary"]["routes_count"], "routes_without_documented_emissions": report["summary"]["routes_without_emissions"]}
            await session.rollback()
        print(json.dumps({"ok": True, "mode": "read_only_service_and_response_validation", "checks": results}, ensure_ascii=True))
        return 0
    except ValidationError as exc:
        print(json.dumps({"ok": False, "error_type": "ValidationError", "locations": [list(error["loc"]) for error in exc.errors()]}))
        return 1
    except Exception as exc:
        print(json.dumps({"ok": False, "error_type": type(exc).__name__, "sqlstate": getattr(getattr(exc, "orig", exc), "sqlstate", None)}))
        return 1
    finally:
        await engine.dispose()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
