from datetime import datetime
from time import perf_counter
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import String, cast, func, literal, select
from sqlalchemy.dialects.postgresql import JSONB, aggregate_order_by
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.helpers import scoped
from app.api.routes import (
    clients,
    drivers,
    notifications,
    orders,
    parameters,
    routes,
    vehicles,
)
from app.core.database import get_db
from app.core.security import CurrentUser, get_current_user
from app.models import (
    Client,
    Driver,
    Notification,
    Order,
    Parameter,
    Profile,
    Route,
    Vehicle,
)
from app.schemas.base import InputModel
from app.schemas.client import ClientResponse
from app.schemas.driver import DriverResponse
from app.schemas.order import OrderResponse
from app.schemas.parameter import ParameterBase, ParameterResponse
from app.schemas.route import RouteResponse
from app.schemas.vehicle import VehicleResponse

router = APIRouter(prefix="/api/v1/bootstrap", tags=["application"])


class NotificationResponse(InputModel):
    id: UUID
    type: str
    title: str
    message: str
    read: bool
    created_at: datetime


class BootstrapResponse(InputModel):
    vehicles: list[VehicleResponse] | None = None
    drivers: list[DriverResponse] | None = None
    clients: list[ClientResponse] | None = None
    orders: list[OrderResponse] | None = None
    routes: list[RouteResponse] | None = None
    parameters: ParameterResponse | None = None
    notifications: list[NotificationResponse] | None = None


LOADERS = {
    "vehicles": vehicles.list_records,
    "drivers": drivers.list_records,
    "clients": clients.list_records,
    "orders": orders.list_records,
    "routes": routes.list_routes,
    "notifications": notifications.list_notifications,
}
ALL_RESOURCES = (*LOADERS, "parameters")
RESPONSE_TYPES = {
    "vehicles": VehicleResponse,
    "drivers": DriverResponse,
    "clients": ClientResponse,
    "orders": OrderResponse,
    "routes": RouteResponse,
    "parameters": ParameterResponse,
    "notifications": NotificationResponse,
}


def json_payload(model, schema):
    # Explicit projection keeps internal columns out and preserves strict API contracts.
    fields = []
    for name in schema.model_fields:
        if name in model.__table__.c:
            fields.extend((name, model.__table__.c[name]))
    return func.jsonb_build_object(*fields)


def postgres_snapshot_statement(user, resources):
    """One round trip and one PostgreSQL statement snapshot for related modules."""
    models = {
        "vehicles": Vehicle,
        "drivers": Driver,
        "clients": Client,
        "orders": Order,
        "routes": Route,
        "notifications": Notification,
    }
    columns = []
    for name in dict.fromkeys(resources):
        if name == "parameters":
            columns.append(
                select(json_payload(Parameter, ParameterResponse))
                .order_by(Parameter.id)
                .limit(1)
                .scalar_subquery()
                .label(name)
            )
            continue
        if name == "notifications" and user.role == "driver":
            columns.append(cast(literal("[]"), JSONB).label(name))
            continue
        model = models[name]
        payload = json_payload(model, RESPONSE_TYPES[name])
        statement = scoped(model, user)
        if model is Driver:
            accounts = (
                select(
                    Profile.driver_id,
                    func.min(cast(Profile.id, String)).label("user_id"),
                )
                .group_by(Profile.driver_id)
                .subquery()
            )
            statement = statement.outerjoin(accounts, accounts.c.driver_id == Driver.id)
            payload = payload.op("||")(
                func.jsonb_build_object("account_user_id", accounts.c.user_id)
            )
        ordering = Notification.created_at.desc() if model is Notification else model.id
        aggregate = func.coalesce(
            func.jsonb_agg(aggregate_order_by(payload, ordering)),
            cast(literal("[]"), JSONB),
        )
        columns.append(
            statement.with_only_columns(aggregate, maintain_column_froms=True)
            .scalar_subquery()
            .label(name)
        )
    return select(*columns)


async def load_resources(db, user, resources):
    if db.bind.dialect.name == "postgresql":
        result = dict(
            (await db.execute(postgres_snapshot_statement(user, resources)))
            .mappings()
            .one()
        )
        if "parameters" in result and result["parameters"] is None:
            result["parameters"] = ParameterResponse(
                id=UUID(int=0), **ParameterBase().model_dump()
            )
        return result
    result = {}
    for name in dict.fromkeys(resources):
        if name == "parameters":
            result[name] = await parameters.get_params(db)
        else:
            result[name] = await LOADERS[name](user, db)
    return result


@router.get("", response_model=BootstrapResponse, response_model_exclude_unset=True)
async def bootstrap(
    response: Response,
    resources: str = ",".join(ALL_RESOURCES),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    requested = resources.split(",")
    if not requested or any(name not in ALL_RESOURCES for name in requested):
        raise HTTPException(422, "Recursos solicitados no válidos")
    started = perf_counter()
    result = await load_resources(db, user, requested)
    response.headers["Server-Timing"] = (
        f"data;dur={(perf_counter() - started) * 1000:.1f}"
    )
    return result
