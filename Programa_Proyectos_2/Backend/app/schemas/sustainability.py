from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.schemas.base import InputModel


class DocumentedValue(InputModel):
    value: float = Field(ge=0)
    source: str = Field(min_length=1, max_length=1000)


class OffsetOption(InputModel):
    name: str = Field(min_length=1, max_length=100)
    unit: Literal["credit", "tree"]
    kg_co2_per_unit: float = Field(gt=0)
    source: str = Field(min_length=1, max_length=1000)
    horizon: str = Field(min_length=1, max_length=100)
    price_pen_per_unit: float | None = Field(default=None, ge=0)
    price_source: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def documented_price(self):
        if self.price_pen_per_unit is not None and not self.price_source:
            raise ValueError("El precio necesita una fuente")
        return self


class SustainabilityConfig(InputModel):
    # Deliberately no market prices, absorption rates or targets by default.
    use_demo_defaults: bool = False
    fuel_prices_pen_per_l: dict[
        Literal["diesel", "gasoline", "hybrid"], DocumentedValue
    ] = Field(default_factory=dict)
    maintenance_pen_per_km: DocumentedValue | None = None
    additional_pen_per_route: DocumentedValue | None = None
    route_emission_limit_kg: DocumentedValue | None = None
    emission_sources: dict[UUID, str] = Field(default_factory=dict, max_length=1000)
    compensation_target_pct: float | None = Field(default=None, ge=0, le=100)
    offset_options: list[OffsetOption] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def source_not_empty(self):
        if any(not s.strip() for s in self.emission_sources.values()):
            raise ValueError("La fuente de cada factor debe estar documentada")
        return self


class ReportPeriod(InputModel):
    start: date
    end: date
    scope: Literal["executed", "planned", "all"] = "executed"

    @model_validator(mode="after")
    def ordered(self):
        if self.end < self.start:
            raise ValueError("La fecha final debe ser posterior o igual a la inicial")
        if (self.end - self.start).days > 366:
            raise ValueError("El periodo máximo es 367 días")
        return self
