from datetime import datetime, timezone
from time import perf_counter
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select

from app.api.helpers import validated_patch
from app.models import Driver, Order, Route, RouteRevision, Vehicle
from app.schemas.order import OrderBase, OrderResponse
from app.schemas.route import RouteResponse
from app.services.route_service import RouteService

TERMINAL_ORDERS = {"delivered", "not_delivered", "cancelled"}
CLOSED_ROUTES = {"finished", "with_incidents", "cancelled"}


class AdministrativeService:
    """Explicit staff corrections, preserving before/after and transactional integrity."""

    def __init__(self, db, user):
        if user.role not in ("admin", "operator"):
            raise HTTPException(403, "Permiso insuficiente")
        self.db, self.user = db, user
        self.started_at = perf_counter()

    async def lock_route(self, route_id):
        original = await self.db.get(Route, route_id)
        if original is None:
            raise HTTPException(404, "Ruta no encontrada")
        driver_id, vehicle_id = original.driver_id, original.vehicle_id
        await self.db.get(Driver, driver_id, with_for_update=True)
        await self.db.get(Vehicle, vehicle_id, with_for_update=True)
        route = (
            await self.db.execute(
                select(Route)
                .where(Route.id == route_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
        ).scalar_one_or_none()
        if route is None or (route.driver_id, route.vehicle_id) != (
            driver_id,
            vehicle_id,
        ):
            raise HTTPException(409, "La ruta cambió; recargue y reintente")
        orders = list(
            (
                await self.db.execute(
                    select(Order)
                    .where(Order.route_id == str(route.id))
                    .order_by(Order.id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).scalars()
        )
        return route, orders

    async def lock_order(self, order_id):
        original = await self.db.get(Order, order_id)
        if original is None:
            raise HTTPException(404, "Pedido no encontrado")
        if original.route_id:
            route, orders = await self.lock_route(UUID(original.route_id))
            order = next((o for o in orders if o.id == order_id), None)
            if order is None:
                raise HTTPException(
                    409, "El pedido cambió de ruta; recargue y reintente"
                )
            return order, route, orders
        order = (
            await self.db.execute(
                select(Order)
                .where(Order.id == order_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
        ).scalar_one_or_none()
        if order is None:
            raise HTTPException(404, "Pedido no encontrado")
        if order.route_id:
            raise HTTPException(409, "El pedido fue asignado; recargue y reintente")
        return order, None, [order]

    @staticmethod
    def snapshot(route, orders):
        return {
            "route": RouteResponse.model_validate(route).model_dump(mode="json")
            if route
            else None,
            "orders": [
                OrderResponse.model_validate(o).model_dump(mode="json") for o in orders
            ],
        }

    def audit(self, route, reason, action, before, after, order_id=None):
        self.db.add(
            RouteRevision(
                route_id=route.id if route else None,
                route_code=route.code if route else "SIN-RUTA",
                actor_id=self.user.id,
                reason=reason,
                outcome="success",
                elapsed_ms=int((perf_counter() - self.started_at) * 1000),
                before=before,
                after=after,
                request={
                    "action": action,
                    "order_id": str(order_id) if order_id else None,
                },
                result={
                    "action": action,
                    "orderId": str(order_id) if order_id else None,
                },
                created_at=datetime.now(timezone.utc),
            )
        )

    @staticmethod
    def release_order(order):
        order.status, order.route_id, order.driver_id, order.delivery_order = (
            "pending",
            None,
            None,
            None,
        )
        order.delivered_at = order.incident_reason = order.incident_notes = None

    async def sync_route(self, route, remaining):
        # Use the current order records, not stale JSON stops, when withdrawing orders.
        route.stops = [
            {
                "orderId": str(o.id),
                "order": i + 1,
                "clientName": "",
                "address": o.street,
                "district": o.district,
                "lat": float(o.lat),
                "lng": float(o.lng),
                "timeWindow": f"{o.time_window_start} - {o.time_window_end}",
                "status": o.status,
            }
            for i, o in enumerate(remaining)
        ]
        if remaining:
            plan = {"stops": route.stops}
            await RouteService(self.db, None, None).populate_client_names(
                [plan], remaining
            )
            route.stops = plan["stops"]
        for i, order in enumerate(remaining):
            order.delivery_order = i + 1
        route.total_deliveries = len(remaining)
        route.completed_deliveries = sum(o.status == "delivered" for o in remaining)
        route.requires_reoptimization = (
            bool(remaining) and route.status not in CLOSED_ROUTES
        )
        # Keep prior metrics for the audit trail; do not invent travel already performed.
        route.environmental_basis = {
            **(route.environmental_basis or {}),
            "invalidated_by_administrative_change": True,
        }
        if not remaining:
            route.status = "cancelled"
        route.version += 1
        if route.status == "cancelled":
            await self.release_resources(route)

    async def release_resources(self, route):
        for model, column, resource_id in [
            (Driver, Route.driver_id, route.driver_id),
            (Vehicle, Route.vehicle_id, route.vehicle_id),
        ]:
            other = (
                await self.db.execute(
                    select(Route.id).where(
                        Route.id != route.id,
                        column == resource_id,
                        Route.status.notin_(CLOSED_ROUTES),
                    )
                )
            ).first()
            resource = await self.db.get(model, resource_id)
            if not other and resource and resource.status == "in_route":
                resource.status = "available" if resource.available else "unavailable"

    async def edit_order(self, order_id, changes, reason):
        order, route, orders = await self.lock_order(order_id)
        before = self.snapshot(route, orders)
        if {
            "status",
            "route_id",
            "driver_id",
            "delivery_order",
            "incident_reason",
            "incident_notes",
        } & changes.model_fields_set:
            raise HTTPException(422, "No se permite inyectar estados ni asignaciones")
        validated_patch(order, changes, OrderBase)
        self.release_order(order)
        if route:
            await self.sync_route(route, [o for o in orders if o.id != order_id])
        self.audit(
            route,
            reason,
            "administrative_order_edit",
            before,
            self.snapshot(route, orders),
            order_id,
        )
        await self.db.commit()
        return order

    async def delete_order(self, order_id, reason):
        order, route, orders = await self.lock_order(order_id)
        before = self.snapshot(route, orders)
        remaining = [o for o in orders if o.id != order_id]
        if route:
            await self.sync_route(route, remaining)
        await self.db.delete(order)
        self.audit(
            route,
            reason,
            "administrative_order_delete",
            before,
            self.snapshot(route, remaining),
            order_id,
        )
        await self.db.commit()
        return {
            "status": "deleted",
            "route_id": str(route.id) if route else None,
            "route_status": route.status if route else None,
        }

    async def cancel_route(self, route_id, reason):
        route, orders = await self.lock_route(route_id)
        if route.status == "cancelled":
            return route
        if route.status in ("finished", "with_incidents"):
            raise HTTPException(409, "La ruta ya está cerrada")
        before = self.snapshot(route, orders)
        retained = []
        for order in orders:
            if order.status in TERMINAL_ORDERS:
                retained.append(order)
            else:
                self.release_order(order)
        route.status = "cancelled"
        await self.sync_route(route, retained)
        route.requires_reoptimization = False
        self.audit(
            route,
            reason,
            "administrative_route_cancel",
            before,
            self.snapshot(route, orders),
        )
        await self.db.commit()
        return route
