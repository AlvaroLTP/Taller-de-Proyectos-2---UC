from sqlalchemy import or_, select

from app.models import Driver, Order, Parameter, Route, Vehicle
from app.schemas.parameter import ParameterBase
from app.services.optimization_service import compatible_pair


class RouteValidationService:
    def __init__(self, db):
        self.db = db

    async def load(self, order_ids, vehicle_ids, driver_ids, date, lock=False):
        context = {"date": date}
        # All callers take resource locks in the same order.
        for key, model, ids in [
            ("drivers", Driver, driver_ids),
            ("vehicles", Vehicle, vehicle_ids),
            ("orders", Order, order_ids),
        ]:
            stmt = select(model).where(model.id.in_(ids)).order_by(model.id)
            if lock:
                stmt = stmt.with_for_update()
            context[key] = list((await self.db.execute(stmt)).scalars().all())
        params = (
            (await self.db.execute(select(Parameter).order_by(Parameter.id)))
            .scalars()
            .first()
        )
        context["parameters"] = (
            ParameterBase.model_validate(params) if params else ParameterBase()
        )
        active = (
            (
                await self.db.execute(
                    select(Route).where(
                        Route.date == date,
                        Route.status.notin_(
                            ["finished", "with_incidents", "cancelled"]
                        ),
                        or_(
                            Route.driver_id.in_(driver_ids),
                            Route.vehicle_id.in_(vehicle_ids),
                        ),
                    )
                )
            )
            .scalars()
            .all()
        )
        errors = []
        for key, ids in [
            ("orders", order_ids),
            ("vehicles", vehicle_ids),
            ("drivers", driver_ids),
        ]:
            if not ids:
                errors.append(f"No se seleccionaron {key}")
            if len(ids) != len(set(ids)):
                errors.append(f"Identificadores duplicados en {key}")
            if len(context[key]) != len(ids):
                errors.append(f"Hay {key} inexistentes")
        if active:
            errors.append("Hay recursos asignados a otra ruta activa en esa fecha")
        for item in context["drivers"] + context["vehicles"]:
            if not item.available or item.status != "available":
                errors.append(f"Recurso no disponible: {item.id}")
        for order in context["orders"]:
            if order.status != "pending" or order.route_id:
                errors.append(
                    f"El pedido {order.code} ya está asignado o no está pendiente"
                )
            if order.delivery_date != date:
                errors.append(f"Fecha incompatible: {order.code}")
            if order.restrictions or order.requires_phone_coordination:
                errors.append(
                    f"{order.code}: las restricciones de texto o coordinación requieren revisión manual antes de planificar"
                )
        vehicles, drivers = context["vehicles"], context["drivers"]
        parameters = context["parameters"]
        if (
            vehicles
            and drivers
            and not any(compatible_pair(d, v) for d in drivers for v in vehicles)
        ):
            assigned_ids = {d.vehicle_id for d in drivers if d.vehicle_id}
            codes = (
                dict(
                    (
                        await self.db.execute(
                            select(Vehicle.id, Vehicle.code).where(
                                Vehicle.id.in_(assigned_ids)
                            )
                        )
                    ).all()
                )
                if assigned_ids
                else {}
            )
            for driver in drivers:
                if driver.vehicle_id:
                    errors.append(
                        f"{driver.name} tiene asignado {codes.get(driver.vehicle_id, 'otro vehículo')}. Seleccione ese vehículo o cambie la asignación en Conductores."
                    )
            if not assigned_ids:
                errors.append(
                    "Los vehículos seleccionados están asignados a otros conductores. Revise las asignaciones en Conductores."
                )
        if vehicles:
            max_weight = max(
                min(
                    float(v.capacity_kg),
                    parameters.max_weight_kg,
                    parameters.max_vehicle_capacity_kg,
                )
                for v in vehicles
            )
            max_volume = max(
                min(float(v.capacity_m3), parameters.max_volume_m3) for v in vehicles
            )
            for order in context["orders"]:
                if float(order.weight_kg) > max_weight:
                    errors.append(
                        f"{order.code} requiere {float(order.weight_kg):g} kg; ningún vehículo seleccionado admite ese peso (máximo efectivo {max_weight:g} kg)."
                    )
                if float(order.volume_m3) > max_volume:
                    errors.append(
                        f"{order.code} requiere {float(order.volume_m3):g} m³; ningún vehículo seleccionado admite ese volumen (máximo efectivo {max_volume:g} m³). Seleccione un vehículo con mayor capacidad."
                    )
        context["errors"] = errors
        return context

    async def validate(self, order_ids, vehicle_ids, driver_ids, date):
        from app.services.optimization_service import BasicOptimizationService

        context = await self.load(order_ids, vehicle_ids, driver_ids, date)
        if not context["errors"]:
            result = await BasicOptimizationService().generate_routes(context)
            context["errors"].extend(result.metrics["errors"])
        return {
            "valid": not context["errors"],
            "errors": context["errors"],
            "warnings": [],
        }
