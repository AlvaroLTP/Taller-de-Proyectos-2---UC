from collections import defaultdict
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from math import ceil

from sqlalchemy import func, select

from app.models import Order, Route, SustainabilitySetting, Vehicle
from app.schemas.sustainability import SustainabilityConfig
from app.services.sustainability_defaults import (
    DEMO_FACTOR_SOURCE,
    contains_demo_values,
)


def rounded(value, digits=3):
    if value is None:
        return None
    return float(
        Decimal(str(value)).quantize(Decimal(10) ** -digits, rounding=ROUND_HALF_UP)
    )


def complete_sum(values):
    return None if any(v is None for v in values) else rounded(sum(values))


class SustainabilityService:
    def __init__(self, db):
        self.db = db

    async def configuration(self):
        row = await self.db.get(SustainabilitySetting, 1)
        return (
            SustainabilityConfig.model_validate(row.data)
            if row
            else SustainabilityConfig()
        )

    async def attach_basis(self, plans, vehicles, parameters=None):
        config = await self.configuration()
        depot = parameters.depot if parameters else None
        by_id = {v.id: v for v in vehicles}
        for plan in plans:
            vehicle = by_id[plan["vehicle_id"]]
            plan["environmental_basis"] = {
                "method": "geographic_estimate_with_origin_v2" if depot else "geographic_estimate_between_stops_v1",
                "depot": depot.model_dump() if depot else None,
                "distance_unit": "km",
                "emission_unit": "kg_CO2",
                "factor_unit": "kg_CO2/km",
                "factor": float(vehicle.emissions_per_km),
                "factor_source": config.emission_sources.get(vehicle.id) or (DEMO_FACTOR_SOURCE if config.use_demo_defaults else None),
                "demonstration_data": contains_demo_values(config),
                "vehicle_id": str(vehicle.id),
                "vehicle_type": vehicle.type,
                "fuel_type": vehicle.fuel_type,
                "consumption_km_per_l": float(vehicle.consumption_km_per_l),
                "limitations": ("Incluye origen y regreso configurado. " if depot else "Sin depósito. ") + "Distancia geográfica estimada, sin carreteras, tráfico, GPS ni consumo medido. Emisiones directas estimadas; no ciclo de vida.",
            }

    async def report(self, period, user):
        config = await self.configuration()
        days = (period.end - period.start).days + 1
        previous_start = (
            period.start - timedelta(days=days)
            if period.start.toordinal() > days
            else period.start
        )
        # One aggregate statement for routes, vehicles and actual delivered orders in both periods.
        deliveries = (
            select(Order.route_id, func.count().label("completed"))
            .where(Order.status == "delivered")
            .group_by(Order.route_id)
            .subquery()
        )
        statement = (
            select(Route, Vehicle.code, deliveries.c.completed)
            .join(Vehicle, Route.vehicle_id == Vehicle.id)
            .outerjoin(deliveries, deliveries.c.route_id == Route.id)
            .where(
                Route.date >= previous_start.isoformat(),
                Route.date <= period.end.isoformat(),
            )
            .order_by(Route.date, Route.code)
        )
        if user.role == "driver":
            statement = statement.where(Route.driver_id == user.driver_id)
        if period.scope == "executed":
            statement = statement.where(
                Route.status.in_(["finished", "with_incidents"])
            )
        elif period.scope == "planned":
            statement = statement.where(Route.status.in_(["pending", "preparing"]))
        rows = (await self.db.execute(statement)).all()
        current, previous = [], []
        for route, code, completed in rows:
            item = self.route_metrics(route, code, completed or 0, config)
            (current if route.date >= period.start.isoformat() else previous).append(
                item
            )
        summary = self.aggregate(current)
        prev_summary = self.aggregate(previous)
        proposals = []
        target = None
        if (
            summary["emissions_kg_co2"] is not None
            and config.compensation_target_pct is not None
        ):
            target = summary["emissions_kg_co2"] * config.compensation_target_pct / 100
            for option in config.offset_options:
                quantity = ceil(target / option.kg_co2_per_unit)
                proposals.append(
                    {
                        **option.model_dump(),
                        "quantity": quantity,
                        "proposed_kg_co2": rounded(quantity * option.kg_co2_per_unit),
                        "estimated_cost_pen": rounded(
                            quantity * option.price_pen_per_unit, 2
                        )
                        if option.price_pen_per_unit is not None
                        else None,
                    }
                )
        return {
            "period": period.model_dump(mode="json"),
            "demonstration_data": contains_demo_values(config) or any(r["basis"].get("demonstration_data") or r["basis"].get("demonstration_fallback") for r in current),
            "previous_period": {
                "start": previous_start.isoformat(),
                "end": (period.start - timedelta(days=1)).isoformat()
                if period.start.toordinal() > 1
                else None,
            },
            "summary": summary,
            "previous_summary": prev_summary,
            "comparison": {
                "emissions_change_kg": rounded(
                    summary["emissions_kg_co2"] - prev_summary["emissions_kg_co2"]
                )
                if current
                and previous
                and summary["emissions_kg_co2"] is not None
                and prev_summary["emissions_kg_co2"] is not None
                else None,
                "cost_change_pen": rounded(
                    summary["total_cost_pen"] - prev_summary["total_cost_pen"], 2
                )
                if current
                and previous
                and summary["total_cost_pen"] is not None
                and prev_summary["total_cost_pen"] is not None
                else None,
            },
            "routes": current,
            "vehicles": self.group(current, "vehicle_id", "vehicle_code"),
            "fuels": self.group(current, "fuel_type", "fuel_type"),
            "compensation": {
                "status": "proposal_not_executed",
                "target_pct": config.compensation_target_pct,
                "target_kg_co2": rounded(target),
                "alternatives": proposals,
                "route_versions": [
                    {"id": r["route_id"], "version": r["version"]} for r in current
                ],
                "note": "Alternativas excluyentes. No se suman ni acreditan compensaciones ejecutadas. Requieren verificación y contratación externa.",
            },
            "methodology": "Distancias geográficas y CO2 estimados, incluso en rutas finalizadas. Incluyen origen y regreso únicamente cuando figuran en la versión de la ruta. Fórmula: km × kg CO2/km; sin segundo factor. Sin datos medidos ni evidencia de compensación ejecutada.",
            "configuration": config.model_dump(mode="json")
            if user.role != "driver"
            else None,
        }

    @staticmethod
    def route_metrics(route, vehicle_code, completed, config):
        # A reporting fallback must never mutate the immutable stored route snapshot.
        basis = dict(route.environmental_basis or {})
        method_known = basis.get("method") in ("geographic_estimate_between_stops_v1", "geographic_estimate_with_origin_v2")
        missing_origin = (
            basis.get("method") == "geographic_estimate_between_stops_v1"
            and len(route.stops) == 1
            and float(route.total_distance_km) == 0
        )
        known_distance = (
            method_known
            and not missing_origin
            and not basis.get("invalidated_by_administrative_change")
            and route.status != "cancelled"
        )
        km = float(route.total_distance_km) if known_distance else None
        factor = basis.get("factor")
        source = basis.get("factor_source")
        if not source and config.use_demo_defaults and isinstance(factor, (int, float)) and factor >= 0:
            source = DEMO_FACTOR_SOURCE
            basis["factor_source"] = source
            basis["demonstration_fallback"] = True
        emissions = (
            rounded(km * factor)
            if km is not None and factor is not None and source
            else None
        )
        fuel = basis.get("fuel_type", "unknown")
        efficiency = basis.get("consumption_km_per_l", 0)
        liters = (
            km / efficiency
            if km is not None
            and efficiency > 0
            and fuel in ("diesel", "gasoline", "hybrid")
            else None
        )
        price = config.fuel_prices_pen_per_l.get(fuel)
        fuel_cost = liters * price.value if liters is not None and price else None
        maintenance = (
            km * config.maintenance_pen_per_km.value
            if km is not None and config.maintenance_pen_per_km
            else None
        )
        extra = (
            config.additional_pen_per_route.value
            if config.additional_pen_per_route
            else None
        )
        total = (
            fuel_cost + maintenance + extra
            if all(v is not None for v in (fuel_cost, maintenance, extra))
            else None
        )
        limit = config.route_emission_limit_kg
        missing = []
        if basis.get("invalidated_by_administrative_change"):
            missing.append(
                "Planificación modificada administrativamente; las métricas anteriores permanecen en el historial y requieren revisión."
            )
        if missing_origin:
            missing.append(
                "Falta la ubicación real del almacén de salida; con una sola entrega no se ha calculado el traslado ni sus emisiones."
            )
        if not method_known:
            missing.append(
                "Distancia histórica sin metodología verificable (puede proceder del seed)."
            )
        if not source:
            missing.append(
                "Fuente del factor de emisión ausente en la versión planificada; documentar y reoptimizar."
            )
        if fuel_cost is None:
            missing.append(
                "Consumo km/L y precio documentado por litro requeridos; electricidad/GNC necesitan modelo con sus unidades."
            )
        if maintenance is None:
            missing.append("Costo de mantenimiento por km sin configurar.")
        if extra is None:
            missing.append(
                "Costo adicional por ruta sin configurar; puede declararse cero con fuente."
            )
        if limit is None:
            missing.append("Umbral ambiental por ruta sin configurar.")
        return {
            "route_id": str(route.id),
            "route_code": route.code,
            "date": route.date,
            "version": route.version,
            "status": route.status,
            "vehicle_id": str(route.vehicle_id),
            "vehicle_code": vehicle_code,
            "fuel_type": fuel,
            "distance_km": rounded(km),
            "emissions_kg_co2": rounded(emissions),
            "stored_emissions_kg": float(route.emissions_kg_co2),
            "estimated_consumption_l": rounded(liters),
            "completed_deliveries": completed,
            "fuel_cost_pen": rounded(fuel_cost, 2),
            "maintenance_cost_pen": rounded(maintenance, 2),
            "additional_cost_pen": rounded(extra, 2),
            "total_cost_pen": rounded(total, 2),
            "compliant": emissions <= limit.value
            if emissions is not None and limit
            else None,
            "emission_limit_kg": limit.value if limit else None,
            "basis": basis,
            "missing_parameters": missing,
            "requires_reoptimization": route.requires_reoptimization,
        }

    @staticmethod
    def aggregate(rows):
        assessed = [r for r in rows if r["compliant"] is not None]
        return {
            "routes_count": len(rows),
            "distance_km": complete_sum([r["distance_km"] for r in rows]),
            "emissions_kg_co2": complete_sum([r["emissions_kg_co2"] for r in rows]),
            "known_emissions_subtotal_kg": rounded(
                sum(r["emissions_kg_co2"] or 0 for r in rows)
            ),
            "routes_without_emissions": sum(
                r["emissions_kg_co2"] is None for r in rows
            ),
            "estimated_consumption_l": complete_sum(
                [r["estimated_consumption_l"] for r in rows]
            ),
            "fuel_cost_pen": complete_sum([r["fuel_cost_pen"] for r in rows]),
            "maintenance_cost_pen": complete_sum(
                [r["maintenance_cost_pen"] for r in rows]
            ),
            "total_cost_pen": complete_sum([r["total_cost_pen"] for r in rows]),
            "completed_deliveries": sum(r["completed_deliveries"] for r in rows),
            "compliance_pct": rounded(
                sum(r["compliant"] for r in assessed) / len(assessed) * 100, 2
            )
            if assessed
            else None,
            "assessed_routes": len(assessed),
        }

    def group(self, rows, key, label):
        groups = defaultdict(list)
        for row in rows:
            groups[row[key]].append(row)
        return [
            {"id": k, "label": group[0][label], **self.aggregate(group)}
            for k, group in groups.items()
        ]
