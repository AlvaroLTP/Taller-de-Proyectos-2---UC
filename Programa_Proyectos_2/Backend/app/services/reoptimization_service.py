from datetime import datetime, timezone
from time import perf_counter
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import or_, select

from app.api.helpers import validated_patch
from app.models import Driver, Order, Parameter, Route, RouteRevision, Vehicle
from app.schemas.order import OrderBase, OrderResponse
from app.schemas.parameter import ParameterBase
from app.schemas.route import RouteResponse
from app.services.sustainability_service import SustainabilityService


def snapshot(route, orders):
    return {
        "route": RouteResponse.model_validate(route).model_dump(mode="json"),
        "orders": [
            OrderResponse.model_validate(o).model_dump(mode="json") for o in orders
        ],
    }


class ReoptimizationService:
    def __init__(self, db, optimizer, populate_names):
        self.db, self.optimizer, self.populate_names = db, optimizer, populate_names

    async def run(self, route_id, data, user):
        start = perf_counter()
        original = await self.db.get(Route, route_id)
        if original is None:
            raise HTTPException(404, "Ruta no encontrada")
        # Lock resources before route/orders, matching generation and assignment.
        driver_ids = {original.driver_id, data.driver_id or original.driver_id}
        vehicle_ids = {original.vehicle_id, data.vehicle_id or original.vehicle_id}
        drivers = list(
            (
                await self.db.execute(
                    select(Driver)
                    .where(Driver.id.in_(driver_ids))
                    .order_by(Driver.id)
                    .with_for_update()
                )
            ).scalars()
        )
        vehicles = list(
            (
                await self.db.execute(
                    select(Vehicle)
                    .where(Vehicle.id.in_(vehicle_ids))
                    .order_by(Vehicle.id)
                    .with_for_update()
                )
            ).scalars()
        )
        route = (
            await self.db.execute(
                select(Route)
                .where(Route.id == route_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
        ).scalar_one_or_none()
        if route is None:
            raise HTTPException(404, "Ruta no encontrada")
        # Another reoptimization may have changed resources before our locks.
        if route.driver_id not in driver_ids or route.vehicle_id not in vehicle_ids:
            raise HTTPException(409, "La ruta cambió; recargue y reintente")
        orders = list(
            (
                await self.db.execute(
                    select(Order)
                    .where(
                        or_(
                            Order.route_id == str(route_id),
                            Order.id.in_(data.add_order_ids),
                        )
                    )
                    .order_by(Order.id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).scalars()
        )
        before = snapshot(route, orders)
        route_code = route.code
        request = data.model_dump(mode="json")

        def revision(outcome, result, after=None):
            return RouteRevision(
                route_id=route_id,
                route_code=route_code,
                actor_id=user.id,
                reason=data.reason,
                outcome=outcome,
                elapsed_ms=int((perf_counter() - start) * 1000),
                before=before,
                after=after,
                request=request,
                result=result,
            )

        try:
            if route.status not in ("pending", "preparing"):
                raise HTTPException(409, "Solo se reoptimizan rutas sin iniciar")
            if (
                data.expected_version is not None
                and data.expected_version != route.version
            ):
                raise HTTPException(409, "Versión desactualizada; recargue la ruta")
            by_id = {o.id: o for o in orders}
            assigned = {o.id for o in orders if o.route_id == str(route_id)}
            if set(data.add_order_ids) - by_id.keys():
                raise HTTPException(404, "Hay pedidos nuevos inexistentes")
            for oid in data.add_order_ids:
                if (
                    oid in assigned
                    or by_id[oid].status != "pending"
                    or by_id[oid].route_id
                ):
                    raise HTTPException(
                        409, "Solo se incorporan pedidos pendientes sin asignar"
                    )
            if set(data.cancel_order_ids) - assigned:
                raise HTTPException(422, "Solo se cancelan pedidos de esta ruta")
            if set(data.order_updates) - by_id.keys():
                raise HTTPException(
                    422, "Las modificaciones deben corresponder a pedidos seleccionados"
                )
            if set(data.order_updates) & set(data.cancel_order_ids):
                raise HTTPException(422, "No se modifica y cancela el mismo pedido")
            if any(
                o.status not in ("planned", "cancelled")
                for o in orders
                if o.id in assigned
            ):
                raise HTTPException(409, "La ruta contiene pedidos ya procesados")
            for oid, changes in data.order_updates.items():
                forbidden = {
                    "status",
                    "route_id",
                    "driver_id",
                    "delivery_order",
                    "incident_reason",
                    "incident_notes",
                }
                if forbidden & changes.model_fields_set:
                    raise HTTPException(
                        422,
                        "No se permite modificar estado ni asignaciones directamente",
                    )
                validated_patch(by_id[oid], changes, OrderBase)
            for oid in data.cancel_order_ids:
                by_id[oid].status = "cancelled"
            active_orders = [o for o in orders if o.status != "cancelled"]
            if any(
                o.delivery_date != route.date
                or o.restrictions
                or o.requires_phone_coordination
                for o in active_orders
            ):
                raise HTTPException(
                    409,
                    "Fecha incompatible o restricciones que requieren revisión manual",
                )
            driver = next(
                (d for d in drivers if d.id == (data.driver_id or route.driver_id)),
                None,
            )
            vehicle = next(
                (v for v in vehicles if v.id == (data.vehicle_id or route.vehicle_id)),
                None,
            )
            if not driver or not vehicle:
                raise HTTPException(404, "Conductor o vehículo inexistente")
            if any(
                not r.available or r.status != "available" for r in (driver, vehicle)
            ):
                raise HTTPException(
                    409, "Los recursos seleccionados no están disponibles"
                )
            if (driver.vehicle_id and driver.vehicle_id != vehicle.id) or (
                vehicle.driver_id and vehicle.driver_id != driver.id
            ):
                raise HTTPException(
                    409, "Seleccione una pareja de conductor y vehículo compatible"
                )
            conflict = (
                await self.db.execute(
                    select(Route.id).where(
                        Route.id != route_id,
                        Route.date == route.date,
                        Route.status.notin_(["finished", "with_incidents", "cancelled"]),
                        or_(
                            Route.driver_id == driver.id, Route.vehicle_id == vehicle.id
                        ),
                    )
                )
            ).first()
            if conflict:
                raise HTTPException(
                    409, "Los recursos tienen otra ruta activa en esa fecha"
                )
            params = (
                (await self.db.execute(select(Parameter).order_by(Parameter.id)))
                .scalars()
                .first()
            )
            parameters = (
                ParameterBase.model_validate(params) if params else ParameterBase()
            )
            result = await self.optimizer.generate_routes(
                {
                    "date": route.date,
                    "drivers": [driver],
                    "vehicles": [vehicle],
                    "orders": active_orders,
                    "parameters": parameters,
                }
            )
            if result.metrics["errors"] or (active_orders and len(result.routes) != 1):
                raise HTTPException(
                    409, "No se encontró un plan factible para esta ruta"
                )
            if result.routes:
                await self.populate_names(result.routes, active_orders)
                await SustainabilityService(self.db).attach_basis(
                    result.routes, [vehicle], parameters
                )
                plan = result.routes[0]
            else:
                plan = dict(
                    driver_id=driver.id,
                    vehicle_id=vehicle.id,
                    date=route.date,
                    departure_time=driver.shift_start,
                    estimated_arrival_time=driver.shift_start,
                    total_distance_km=0,
                    estimated_time_min=0,
                    emissions_kg_co2=0,
                    completed_deliveries=0,
                    total_deliveries=0,
                    stops=[],
                )
                await SustainabilityService(self.db).attach_basis([plan], [vehicle], parameters)
            positions = {s["orderId"]: s["order"] for s in route.stops}
            new_ids = {s["orderId"] for s in plan["stops"]}
            if new_ids != {str(o.id) for o in active_orders} or len(
                plan["stops"]
            ) != len(new_ids):
                raise HTTPException(
                    409, "El motor devolvió asignaciones incompletas o duplicadas"
                )
            response = {
                "routeId": str(route.id),
                "routeCode": route.code,
                "previousDistance": float(route.total_distance_km),
                "newDistance": plan["total_distance_km"],
                "distanceSaved": round(
                    float(route.total_distance_km) - plan["total_distance_km"], 3
                ),
                "previousEmissions": float(route.emissions_kg_co2),
                "newEmissions": plan["emissions_kg_co2"],
                "emissionsSaved": round(
                    float(route.emissions_kg_co2) - plan["emissions_kg_co2"], 3
                ),
                "stopsReordered": sum(
                    positions.get(s["orderId"]) != s["order"] for s in plan["stops"]
                ),
                "addedOrderIds": sorted(new_ids - positions.keys()),
                "removedOrderIds": sorted(positions.keys() - new_ids),
                "version": route.version + 1,
                "reason": data.reason,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "generationTimeMs": int((perf_counter() - start) * 1000),
            }
            for field, value in plan.items():
                if field != "status":
                    setattr(route, field, value)
            route.version += 1
            route.requires_reoptimization = False
            # Keep the driver's vehicle view consistent with the replacement route.
            driver.vehicle_id, vehicle.driver_id = vehicle.id, driver.id
            sequence = {UUID(s["orderId"]): s["order"] for s in plan["stops"]}
            for order in orders:
                if order.status == "cancelled":
                    order.route_id = order.driver_id = order.delivery_order = None
                else:
                    (
                        order.status,
                        order.route_id,
                        order.driver_id,
                        order.delivery_order,
                    ) = "planned", str(route.id), driver.id, sequence[order.id]
            after = snapshot(route, orders)
            after["parameters"] = parameters.model_dump(mode="json")
            self.db.add(revision("success", response, after))
            await self.db.commit()
            return response
        except HTTPException as exc:
            # Revert staged edits, cancellation and assignments; retain failure audit.
            await self.db.rollback()
            self.db.add(
                revision("failed", {"status": exc.status_code, "detail": exc.detail})
            )
            await self.db.commit()
            raise
