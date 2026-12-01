import asyncio
from types import SimpleNamespace as Item
from uuid import uuid4

import pytest

from app.schemas.parameter import ParameterBase
from app.services.optimization_service import BasicOptimizationService


def context(**parameter_changes):
    driver = Item(id=uuid4(), vehicle_id=None, shift_start="08:00", shift_end="16:00")
    vehicle = Item(
        id=uuid4(),
        driver_id=None,
        capacity_kg=100,
        capacity_m3=10,
        emissions_per_km=0.2,
    )
    order = Item(
        id=uuid4(),
        code="P-1",
        priority="high",
        weight_kg=10,
        volume_m3=1,
        lat=-12.04,
        lng=-77.03,
        time_window_start="09:00",
        time_window_end="16:00",
        pref_time_window_start="09:00",
        pref_time_window_end="16:00",
        requires_special_attention=False,
        no_lunch_hours=False,
        street="Lima",
        district="Lima",
    )
    return {
        "drivers": [driver],
        "vehicles": [vehicle],
        "orders": [order],
        "date": "2026-10-26",
        "parameters": ParameterBase(**parameter_changes),
    }


def plan(ctx):
    return asyncio.run(BasicOptimizationService().generate_routes(ctx))


def test_deterministic_plan():
    ctx = context()
    assert plan(ctx) == plan(ctx)


@pytest.mark.parametrize("field,value", [("weight_kg", 101), ("volume_m3", 11)])
def test_capacity_constraints(field, value):
    ctx = context()
    setattr(ctx["orders"][0], field, value)
    assert plan(ctx).metrics["errors"]


def test_distance_limit():
    ctx = context(max_distance_km=1)
    another = Item(**vars(ctx["orders"][0]))
    another.id, another.code, another.lng = uuid4(), "P-2", -76.8
    ctx["orders"].append(another)
    assert plan(ctx).routes == []


def test_delivery_count_limit_no_partial_result():
    ctx = context(max_deliveries_per_route=1)
    another = Item(**vars(ctx["orders"][0]))
    another.id = uuid4()
    ctx["orders"].append(another)
    assert plan(ctx).routes == []


def test_shift_and_operation_limit():
    ctx = context(max_operation_time_h=0.5)
    assert plan(ctx).metrics["errors"]
    ctx = context()
    ctx["drivers"][0].shift_end = "09:05"
    assert plan(ctx).metrics["errors"]


def test_lunch_window_and_special_attention():
    ctx = context()
    order = ctx["orders"][0]
    order.no_lunch_hours = True
    order.requires_special_attention = True
    order.time_window_start = order.pref_time_window_start = "12:00"
    assert plan(ctx).routes[0]["estimated_arrival_time"] == "14:20"
    order.time_window_end = order.pref_time_window_end = "13:00"
    assert plan(ctx).metrics["errors"]


def test_incompatible_vehicle_assignment():
    ctx = context()
    ctx["drivers"][0].vehicle_id = uuid4()
    assert plan(ctx).metrics["errors"]


def test_chooses_large_compatible_vehicle_instead_of_first_small_vehicle():
    ctx = context()
    ctx["orders"][0].volume_m3 = 10
    small = ctx["vehicles"][0]
    small.capacity_m3 = 8.5
    large = Item(**vars(small))
    large.id, large.capacity_m3 = uuid4(), 20
    ctx["vehicles"].append(large)
    result = plan(ctx)
    assert not result.metrics["errors"]
    assert result.routes[0]["vehicle_id"] == large.id


def test_origin_leg_and_optional_return_are_included():
    from app.services.optimization_service import distance

    origin = {"name": "Origen exclusivo de ensayo", "lat": -12.06, "lng": -77.08}
    ctx = context(depot=origin)
    ctx["drivers"][0].shift_start = "09:00"
    outbound = plan(ctx).routes[0]
    expected = distance(ctx["parameters"].depot, ctx["orders"][0])
    assert outbound["total_distance_km"] == round(expected, 3) > 0
    assert outbound["estimated_time_min"] > 10
    assert outbound["emissions_kg_co2"] == round(round(expected, 3) * 0.2, 3)
    ctx["parameters"].depot.return_to_start = True
    returned = plan(ctx).routes[0]
    assert returned["total_distance_km"] == round(expected * 2, 3)
    assert returned["estimated_time_min"] == 2 * (outbound["estimated_time_min"] - 10) + 10


@pytest.mark.parametrize("limit", ["distance", "shift", "operation", "delivery_window"])
def test_origin_and_return_respect_route_constraints(limit):
    ctx = context(depot={"name": "Ensayo", "lat": -12.06, "lng": -77.08, "return_to_start": True})
    ctx["drivers"][0].shift_start = "09:00"
    if limit == "distance":
        ctx["parameters"].max_distance_km = 8  # outbound fits, return does not
    elif limit == "shift":
        ctx["drivers"][0].shift_end = "09:30"
    elif limit == "operation":
        ctx["parameters"].max_operation_time_h = 0.5
    else:
        ctx["orders"][0].time_window_end = "09:15"
    assert plan(ctx).routes == []
    assert plan(ctx).metrics["errors"]


def test_return_does_not_need_to_fit_delivery_window():
    ctx = context(depot={"name": "Ensayo", "lat": -12.06, "lng": -77.08, "return_to_start": True})
    ctx["drivers"][0].shift_start = "09:00"
    ctx["orders"][0].time_window_end = "09:30"
    assert plan(ctx).routes[0]["estimated_arrival_time"] > "09:30"
