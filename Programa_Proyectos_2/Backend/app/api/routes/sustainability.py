import csv
import io
import json
from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import CurrentUser, get_current_user, require_staff
from app.models import SustainabilitySetting, Vehicle
from app.schemas.sustainability import ReportPeriod, SustainabilityConfig
from app.services.sustainability_defaults import with_demo_defaults
from app.services.sustainability_service import SustainabilityService

router = APIRouter(prefix="/api/v1/sustainability", tags=["sustainability"])


def period_query(
    start: date | None = None,
    end: date | None = None,
    scope: Literal["executed", "planned", "all"] = "executed",
):
    # Lima's operational date (UTC-5); independent of host timezone and tzdata.
    end = end or datetime.now(timezone(timedelta(hours=-5))).date()
    try:
        return ReportPeriod(
            start=start or end - timedelta(days=29), end=end, scope=scope
        )
    except (ValidationError, OverflowError):
        raise HTTPException(
            422, "Periodo inválido: máximo 367 días y fecha final >= fecha inicial"
        ) from None


@router.get("/config", dependencies=[Depends(require_staff)])
async def configuration(db: AsyncSession = Depends(get_db)):
    return await SustainabilityService(db).configuration()


@router.put("/config", dependencies=[Depends(require_staff)])
async def save_configuration(
    data: SustainabilityConfig, db: AsyncSession = Depends(get_db)
):
    # Atomic UPSERT also serializes the first concurrent configuration writes.
    dialect = db.bind.dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    else:
        from sqlalchemy.dialects.sqlite import insert
    statement = insert(SustainabilitySetting).values(
        id=1, data=data.model_dump(mode="json")
    )
    await db.execute(
        statement.on_conflict_do_update(
            index_elements=["id"], set_={"data": statement.excluded.data}
        )
    )
    await db.commit()
    return data


@router.post("/config/demo-defaults", dependencies=[Depends(require_staff)])
async def apply_demo_defaults(db: AsyncSession = Depends(get_db)):
    config = await SustainabilityService(db).configuration()
    vehicles = (await db.execute(select(Vehicle))).scalars().all()
    return await save_configuration(with_demo_defaults(config, vehicles), db)


@router.get("/report")
async def report(
    period: ReportPeriod = Depends(period_query),
    user: CurrentUser = Depends(require_staff),
    db: AsyncSession = Depends(get_db),
):
    return await SustainabilityService(db).report(period, user)


@router.get("/metrics")
async def metrics(
    period: ReportPeriod = Depends(period_query),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # The monitoring dashboard uses the same backend calculations, scoped for drivers.
    result = await SustainabilityService(db).report(period, user)
    summary = result["summary"]
    return {
        "totalEmissionsKgCO2": summary["emissions_kg_co2"],
        "totalDistanceKm": summary["distance_km"],
        "estimatedConsumptionL": summary["estimated_consumption_l"],
        "deliveriesCompleted": summary["completed_deliveries"],
        "emissionsByRoute": [
            {"routeCode": r["route_code"], "emissions": r["emissions_kg_co2"]}
            for r in result["routes"]
        ],
        "emissionsByVehicle": [
            {"vehicleCode": v["label"], "emissions": v["emissions_kg_co2"]}
            for v in result["vehicles"]
        ],
        "efficiencyIndex": round(
            summary["completed_deliveries"] / summary["distance_km"], 2
        )
        if summary["distance_km"]
        else None,
    }


def safe_csv(value):
    # Spreadsheet formula injection prevention for codes and other imported text.
    if isinstance(value, str) and value.lstrip().startswith(
        ("=", "+", "-", "@", "\t", "\r")
    ):
        return "'" + value
    return value


@router.get("/export")
async def export_report(
    period: ReportPeriod = Depends(period_query),
    user: CurrentUser = Depends(require_staff),
    db: AsyncSession = Depends(get_db),
):
    result = await SustainabilityService(db).report(period, user)
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        ["Periodo", period.start.isoformat(), period.end.isoformat(), period.scope]
    )
    writer.writerow(["Metodología", result["methodology"]])
    writer.writerow(["Datos de demostración", "Sí; valores ilustrativos, no tarifas ni mediciones reales" if result["demonstration_data"] else "No"])
    writer.writerow(["Parámetros y fuentes (vigentes al consultar)", json.dumps(result["configuration"], ensure_ascii=False)])
    writer.writerow(["Periodo anterior", result["previous_period"]["start"], result["previous_period"]["end"]])
    writer.writerow(["Comparación", json.dumps(result["comparison"], ensure_ascii=False)])
    writer.writerow(["Resumen anterior", json.dumps(result["previous_summary"], ensure_ascii=False)])
    writer.writerow(["Consolidado por vehículo", json.dumps(result["vehicles"], ensure_ascii=False)])
    writer.writerow(["Compensación propuesta, no ejecutada", json.dumps(result["compensation"], ensure_ascii=False)])
    writer.writerow(
        [
            "Ruta",
            "Versión",
            "Fecha",
            "Vehículo",
            "km estimados",
            "kg CO2 estimados",
            "Combustible PEN",
            "Total PEN",
            "Cumple",
            "Factor kg CO2/km",
            "Fuente",
            "Parámetros pendientes",
        ]
    )
    for r in result["routes"]:
        writer.writerow(
            [
                safe_csv(v)
                for v in [
                    r["route_code"],
                    r["version"],
                    r["date"],
                    r["vehicle_code"],
                    r["distance_km"],
                    r["emissions_kg_co2"],
                    r["fuel_cost_pen"],
                    r["total_cost_pen"],
                    "Sin evaluar"
                    if r["compliant"] is None
                    else "Sí"
                    if r["compliant"]
                    else "No",
                    r["basis"].get("factor"),
                    r["basis"].get("factor_source"),
                    "; ".join(r["missing_parameters"]),
                ]
            ]
        )
    writer.writerow(
        [
            "TOTAL",
            "",
            "",
            "",
            result["summary"]["distance_km"],
            result["summary"]["emissions_kg_co2"],
            result["summary"]["fuel_cost_pen"],
            result["summary"]["total_cost_pen"],
        ]
    )
    return Response(
        "\ufeff" + output.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="sostenibilidad-{period.start}-{period.end}.csv"'
        },
    )
