from datetime import date as Date
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas.base import InputModel
from app.schemas.order import OrderUpdate


class RouteValidationRequest(InputModel):
    order_ids: list[UUID] = Field(default_factory=list, max_length=500)
    vehicle_ids: list[UUID] = Field(default_factory=list, max_length=100)
    driver_ids: list[UUID] = Field(default_factory=list, max_length=100)
    date: str

    @field_validator("order_ids", "vehicle_ids", "driver_ids")
    @classmethod
    def unique_ids(cls, value):
        if len(set(value)) != len(value):
            raise ValueError("No se permiten identificadores duplicados")
        return value

    @field_validator("date")
    @classmethod
    def valid_date(cls, value):
        if Date.fromisoformat(value).isoformat() != value:
            raise ValueError("Se requiere fecha YYYY-MM-DD")
        return value


class RouteValidationResponse(InputModel):
    valid: bool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class RouteGenerateRequest(RouteValidationRequest):
    pass


class RouteGenerateResponse(InputModel):
    routes: list[dict] = Field(default_factory=list)
    generation_time_ms: int = 0
    valid: bool
    errors: list[str] = Field(default_factory=list)


class RouteStatusUpdate(InputModel):
    status: Literal["preparing", "in_route", "finished", "with_incidents"]


class RouteReoptimizeRequest(InputModel):
    reason: str = Field(min_length=1, max_length=500)
    add_order_ids: list[UUID] = Field(default_factory=list, max_length=150)
    cancel_order_ids: list[UUID] = Field(default_factory=list, max_length=150)
    order_updates: dict[UUID, OrderUpdate] = Field(default_factory=dict, max_length=150)
    driver_id: UUID | None = None
    vehicle_id: UUID | None = None
    expected_version: int | None = Field(default=None, ge=1)

    @field_validator("add_order_ids", "cancel_order_ids")
    @classmethod
    def unique_orders(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("No se permiten pedidos duplicados")
        return value


class RouteResponse(InputModel):
    id: UUID
    code: str
    driver_id: UUID
    vehicle_id: UUID
    date: str
    total_distance_km: float
    estimated_time_min: int
    departure_time: str
    estimated_arrival_time: str
    emissions_kg_co2: float
    status: str
    completed_deliveries: int
    total_deliveries: int
    stops: list[dict] = Field(default_factory=list)
    version: int = 1
    requires_reoptimization: bool = False
    environmental_basis: dict | None = None
