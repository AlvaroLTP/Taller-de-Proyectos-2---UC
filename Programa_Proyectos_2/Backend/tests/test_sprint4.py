import csv
import io
from time import perf_counter
from uuid import UUID, uuid4

import pytest
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from app.core import database
from app.models import Order, Route


def configure(api, seed):
    data = {
        "fuel_prices_pen_per_l": {
            "diesel": {
                "value": 5,
                "source": "Tarifa exclusiva de ensayo; no usar en operación",
            }
        },
        "maintenance_pen_per_km": {"value": 1, "source": "Contrato de ensayo"},
        "additional_pen_per_route": {"value": 2, "source": "Cargo de ensayo"},
        "route_emission_limit_kg": {"value": 0.1, "source": "Meta de ensayo"},
        "emission_sources": {
            seed["vehicle"]["id"]: "Factor de ensayo: 0.2 kg CO2/km, vehículo V-1"
        },
        "compensation_target_pct": 80,
        "offset_options": [
            {
                "name": "Alternativa de ensayo",
                "unit": "credit",
                "kg_co2_per_unit": 1000,
                "source": "Hipótesis exclusiva del test",
                "horizon": "Periodo de ensayo",
                "price_pen_per_unit": 40,
                "price_source": "Cotización de ensayo",
            }
        ],
    }
    response = api.put("/api/v1/sustainability/config", json=data)
    assert response.status_code == 200, response.text
    return data


def new_order(api, seed, code="P-2", **updates):
    body = {k: v for k, v in seed["order"].items() if k not in ("id", "delivered_at")}
    body.update(code=code, lng=-77.01)
    body.update(updates)
    response = api.post("/api/v1/orders/", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def generate(api, seed, second=True):
    if second:
        extra = new_order(api, seed)
        seed["plan"]["order_ids"].append(extra["id"])
    result = api.post("/api/v1/routes/generate", json=seed["plan"])
    assert result.status_code == 200, result.text
    assert result.json()["valid"], result.text
    return result.json()["routes"][0]


def report(api, scope="all", **period):
    response = api.get(
        "/api/v1/sustainability/report",
        params={"start": "2026-10-26", "end": "2026-10-26", "scope": scope, **period},
    )
    assert response.status_code == 200, response.text
    return response.json()


def reopt(api, route, **changes):
    return api.post(
        f"/api/v1/routes/{route['id']}/reoptimize",
        json={"reason": "Cambio operativo de ensayo", **changes},
    )


def test_origin_configuration_snapshots_and_reoptimization(api, seed):
    configure(api, seed)
    origin = {"name": "Depósito de ensayo", "lat": -12.06, "lng": -77.08, "return_to_start": True}
    response = api.put("/api/v1/parameters/", json={"depot": origin})
    assert response.status_code == 200, response.text
    assert response.json()["depot"] == origin
    route = generate(api, seed, second=False)
    assert route["total_distance_km"] > 0
    assert route["environmental_basis"]["method"] == "geographic_estimate_with_origin_v2"
    assert route["environmental_basis"]["depot"] == origin
    assert report(api)["summary"]["emissions_kg_co2"] > 0
    changed = {**origin, "return_to_start": False}
    assert api.put("/api/v1/parameters/", json={"depot": changed}).status_code == 200
    assert api.get(f"/api/v1/routes/{route['id']}").json() == route
    response = reopt(api, route, expected_version=1)
    assert response.status_code == 200, response.text
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert saved["environmental_basis"]["depot"] == changed
    assert saved["total_distance_km"] == pytest.approx(route["total_distance_km"] / 2, abs=0.001)
    history = api.get(f"/api/v1/routes/{route['id']}/history").json()
    assert history[0]["before"]["route"]["environmental_basis"]["depot"] == origin
    assert api.put("/api/v1/parameters/", json={"depot": None}).json()["depot"] is None


@pytest.mark.parametrize("depot", [{"name": "Ensayo", "lat": -91, "lng": 0}, {"name": "Ensayo", "lat": 0}, {"name": " ", "lat": 0, "lng": 0}])
def test_invalid_origin_rejected(api, depot):
    assert api.put("/api/v1/parameters/", json={"depot": depot}).status_code == 422


def test_reopt_modification_add_cancel_history_and_environment(api, seed):
    configure(api, seed)
    route = generate(api, seed)
    extra = new_order(api, seed, code="P-3", lng=-77.0)
    changed = seed["order"]["id"]
    cancelled = seed["plan"]["order_ids"][1]
    old_report = report(api)
    response = reopt(
        api,
        route,
        add_order_ids=[extra["id"]],
        cancel_order_ids=[cancelled],
        order_updates={changed: {"priority": "high", "weight_kg": 150, "lng": -77.06}},
        expected_version=1,
    )
    assert response.status_code == 200, response.text
    assert response.json()["version"] == 2
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert {s["orderId"] for s in saved["stops"]} == {changed, extra["id"]}
    cancelled_order = api.get(f"/api/v1/orders/{cancelled}").json()
    assert (
        cancelled_order["status"] == "cancelled" and cancelled_order["route_id"] is None
    )
    assert api.get(f"/api/v1/orders/{changed}").json()["weight_kg"] == 150
    history = api.get(f"/api/v1/routes/{route['id']}/history").json()
    assert len(history) == 1 and history[0]["outcome"] == "success"
    assert history[0]["before"]["route"] == route
    assert history[0]["after"]["route"] == saved
    assert history[0]["created_at"] and history[0]["actor_id"]
    current_report = report(api)
    assert (
        current_report["summary"]["emissions_kg_co2"]
        != old_report["summary"]["emissions_kg_co2"]
    )
    assert current_report["compensation"]["route_versions"] == [
        {"id": route["id"], "version": 2}
    ]
    assert len(api.get("/api/v1/routes/").json()) == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"weight_kg": 1001},
        {"volume_m3": 11},
        {"time_window_start": "17:00", "time_window_end": "18:00"},
        {"delivery_date": "2026-10-27"},
        {"requires_phone_coordination": True},
        {"status": "delivered"},
        {"time_window_end": "08:00"},
    ],
)
def test_failed_reopt_rolls_back_staged_edits_and_records_failure(api, seed, changes):
    route = generate(api, seed)
    oid = seed["order"]["id"]
    original_order = api.get(f"/api/v1/orders/{oid}").json()
    response = reopt(api, route, order_updates={oid: changes})
    assert response.status_code in (409, 422), response.text
    assert api.get(f"/api/v1/routes/{route['id']}").json() == route
    assert api.get(f"/api/v1/orders/{oid}").json() == original_order
    history = api.get(f"/api/v1/routes/{route['id']}/history").json()
    assert history[-1]["outcome"] == "failed" and history[-1]["after"] is None


def test_cancelled_order_detached_and_empty_reoptimization(api, seed):
    route = generate(api, seed, second=False)
    assert (
        api.put(
            f"/api/v1/orders/{seed['order']['id']}/status", json={"status": "cancelled"}
        ).status_code
        == 200
    )
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert saved["requires_reoptimization"]
    assert (
        api.put(
            f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"}
        ).status_code
        == 409
    )
    assert reopt(api, route).status_code == 200
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert saved["stops"] == [] and saved["total_distance_km"] == 0
    assert (
        api.put(
            f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"}
        ).status_code
        == 409
    )


@pytest.mark.parametrize(
    "resource,key,changes",
    [
        ("vehicles", "vehicle", {"capacity_kg": 50}),
        ("vehicles", "vehicle", {"available": False}),
        ("drivers", "driver", {"available": False}),
        ("drivers", "driver", {"shift_end": "08:30"}),
    ],
)
def test_operational_resource_changes_prevent_invalid_dispatch(
    api, seed, resource, key, changes
):
    route = generate(api, seed)
    response = api.patch(f"/api/v1/{resource}/{seed[key]['id']}", json=changes)
    assert response.status_code == 200, response.text
    original = api.get(f"/api/v1/routes/{route['id']}").json()
    assert original["requires_reoptimization"]
    assert reopt(api, route).status_code == 409
    assert api.get(f"/api/v1/routes/{route['id']}").json() == original


def test_replace_unavailable_resources_and_prevent_duplicate_order(api, seed):
    route = generate(api, seed)
    api.patch(f"/api/v1/drivers/{seed['driver']['id']}", json={"available": False})
    driver = api.post(
        "/api/v1/drivers/",
        json={
            "name": "Relevo",
            "dni": "87654321",
            "phone": "999111222",
            "license": "LIC-2",
        },
    ).json()
    body = {k: v for k, v in seed["vehicle"].items() if k not in ("id", "driver_id")}
    body.update(code="V-2", plate="XYZ-123")
    vehicle = api.post("/api/v1/vehicles/", json=body).json()
    result = reopt(api, route, driver_id=driver["id"], vehicle_id=vehicle["id"])
    assert result.status_code == 200, result.text
    orders = api.get("/api/v1/orders/").json()
    assert all(o["driver_id"] == driver["id"] for o in orders)
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert saved["driver_id"] == driver["id"] and saved["vehicle_id"] == vehicle["id"]
    assert reopt(api, route, add_order_ids=[orders[0]["id"]]).status_code == 409
    assert reopt(api, route, expected_version=1).status_code == 409
    api.users["driver"].driver_id = UUID(driver["id"])
    api.headers["Authorization"] = "Bearer driver"
    assert api.get("/api/v1/vehicles/").json()[0]["id"] == vehicle["id"]


def test_missing_costs_factors_and_targets_are_not_reported_as_zero(api, seed):
    generate(api, seed)
    result = report(api)
    assert result["summary"]["total_cost_pen"] is None
    assert result["summary"]["emissions_kg_co2"] is None
    assert result["summary"]["compliance_pct"] is None
    assert result["compensation"]["target_kg_co2"] is None
    assert result["compensation"]["alternatives"] == []
    assert result["routes"][0]["missing_parameters"]


def test_single_delivery_without_origin_does_not_claim_zero_travel_or_emissions(
    api, seed
):
    configure(api, seed)
    route = generate(api, seed, second=False)
    assert route["total_distance_km"] == 0
    result = report(api)
    assert result["summary"]["distance_km"] is None
    assert result["summary"]["emissions_kg_co2"] is None
    assert result["summary"]["total_cost_pen"] is None
    assert any(
        "almacén de salida" in message
        for message in result["routes"][0]["missing_parameters"]
    )


def test_report_formula_units_cost_compliance_export_and_proposal(api, seed):
    configure(api, seed)
    route = generate(api, seed)
    result = report(api)
    km = route["total_distance_km"]
    assert result["summary"]["emissions_kg_co2"] == pytest.approx(round(km * 0.2, 3))
    assert result["routes"][0]["fuel_cost_pen"] == pytest.approx(round(km / 10 * 5, 2))
    assert result["routes"][0]["total_cost_pen"] == pytest.approx(
        round(km / 10 * 5 + km + 2, 2)
    )
    assert result["summary"]["compliance_pct"] == 0
    assert (
        result["vehicles"][0]["emissions_kg_co2"]
        == result["summary"]["emissions_kg_co2"]
    )
    assert result["compensation"]["status"] == "proposal_not_executed"
    assert result["compensation"]["alternatives"][0]["quantity"] == 1
    assert result["compensation"]["alternatives"][0]["estimated_cost_pen"] == 40
    assert report(api) == result  # Repeated reads never accumulate emissions.
    assert report(api, scope="executed")["summary"]["routes_count"] == 0
    api.put(f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"})
    for oid in seed["plan"]["order_ids"]:
        assert (
            api.put(
                f"/api/v1/orders/{oid}/status", json={"status": "delivered"}
            ).status_code
            == 200
        )
    assert (
        api.put(
            f"/api/v1/routes/{route['id']}/status", json={"status": "finished"}
        ).status_code
        == 200
    )
    assert report(api, scope="executed")["summary"]["completed_deliveries"] == 2
    exported = api.get(
        "/api/v1/sustainability/export",
        params={"start": route["date"], "end": route["date"]},
    )
    assert (
        exported.status_code == 200 and "text/csv" in exported.headers["content-type"]
    )
    assert "attachment" in exported.headers["content-disposition"]
    parsed = list(csv.reader(io.StringIO(exported.text.lstrip("\ufeff"))))
    assert parsed[-1][0] == "TOTAL" and parsed[-1][5] == str(round(km * 0.2, 3))


def test_legacy_seed_records_are_explicitly_unverified(api, seed):
    route = generate(api, seed)

    async def legacy():
        async with database.session_factory()() as session:
            await session.execute(
                update(Route)
                .where(Route.id == UUID(route["id"]))
                .values(environmental_basis=None)
            )
            await session.commit()

    api.portal.call(legacy)
    result = report(api)
    assert result["summary"]["distance_km"] is None
    assert result["summary"]["emissions_kg_co2"] is None
    assert "histórica" in result["routes"][0]["missing_parameters"][0]


@pytest.mark.parametrize(
    "period",
    [
        {"start": "2026-10-27", "end": "2026-10-26"},
        {"start": "2020-01-01", "end": "2026-10-26"},
        {"start": "invalid"},
        {"scope": "invalid"},
    ],
)
def test_invalid_period(api, period):
    assert api.get("/api/v1/sustainability/report", params=period).status_code == 422


@pytest.mark.parametrize(
    "invalid",
    [
        {"compensation_target_pct": 101},
        {"maintenance_pen_per_km": {"value": -1, "source": "test"}},
        {"fuel_prices_pen_per_l": {"cng": {"value": 1, "source": "invalid units"}}},
        {"emission_sources": {str(uuid4()): " "}},
        {
            "offset_options": [
                {
                    "name": "X",
                    "unit": "tree",
                    "kg_co2_per_unit": 0,
                    "source": "test",
                    "horizon": "1 año",
                }
            ]
        },
        {
            "offset_options": [
                {
                    "name": "X",
                    "unit": "credit",
                    "kg_co2_per_unit": 1000,
                    "source": "test",
                    "horizon": "1 año",
                    "price_pen_per_unit": 10,
                }
            ]
        },
    ],
)
def test_invalid_configuration(api, invalid):
    assert api.put("/api/v1/sustainability/config", json=invalid).status_code == 422


def test_sprint4_access_control(api, seed):
    route = generate(api, seed)
    api.headers["Authorization"] = "Bearer driver"
    for path in ("report", "export", "config"):
        assert api.get("/api/v1/sustainability/" + path).status_code == 403
    assert api.put("/api/v1/sustainability/config", json={}).status_code == 403
    assert api.get(f"/api/v1/routes/{route['id']}/history").status_code == 403
    api.users["driver"].driver_id = uuid4()
    response = api.get(
        "/api/v1/sustainability/metrics",
        params={"start": route["date"], "end": route["date"], "scope": "all"},
    )
    assert response.status_code == 200 and response.json()["emissionsByRoute"] == []
    api.headers.clear()
    assert api.get("/api/v1/sustainability/report").status_code == 401


def test_csv_prevents_formula_injection():
    from app.api.routes.sustainability import safe_csv

    assert safe_csv("=HYPERLINK(test)").startswith("'")
    assert safe_csv(" +formula").startswith("'")
    assert safe_csv(12.5) == 12.5


def test_benchmark_150_orders_15_vehicles(api, seed, record_property):
    """Real endpoint/SQL benchmark with a deterministic synthetic test fixture, not operational data."""
    orders = [seed["order"]["id"]]
    for index in range(1, 150):
        orders.append(
            new_order(api, seed, code=f"PERF-{index}", lng=-77.03 + index * 0.000001)[
                "id"
            ]
        )
    drivers, vehicles = [seed["driver"]["id"]], [seed["vehicle"]["id"]]
    for index in range(1, 15):
        driver = api.post(
            "/api/v1/drivers/",
            json={
                "name": f"Perf {index}",
                "dni": f"{index:08d}",
                "phone": "999111222",
                "license": f"PERF-{index}",
            },
        )
        assert driver.status_code == 201
        drivers.append(driver.json()["id"])
        body = {
            k: v for k, v in seed["vehicle"].items() if k not in ("id", "driver_id")
        }
        body.update(code=f"PERF-{index}", plate=f"PER-{index:03d}")
        vehicle = api.post("/api/v1/vehicles/", json=body)
        assert vehicle.status_code == 201
        vehicles.append(vehicle.json()["id"])
    start = perf_counter()
    result = api.post(
        "/api/v1/routes/generate",
        json={
            **seed["plan"],
            "order_ids": orders,
            "driver_ids": drivers,
            "vehicle_ids": vehicles,
        },
    )
    generation_ms = (perf_counter() - start) * 1000
    assert result.status_code == 200 and result.json()["valid"], result.text
    plans = result.json()["routes"]
    assigned = [s["orderId"] for r in plans for s in r["stops"]]
    assert len(assigned) == len(set(assigned)) == 150
    assert set(assigned) == set(orders)
    reopt_times = []
    for route in plans:
        start = perf_counter()
        assert reopt(api, route).status_code == 200
        reopt_times.append((perf_counter() - start) * 1000)
    total_reopt_ms = sum(reopt_times)
    record_property("generation_150_orders_ms", round(generation_ms, 3))
    record_property("reoptimization_all_routes_ms", round(total_reopt_ms, 3))
    print(
        f"BENCHMARK SQLite/TestClient: 150 pedidos/15 vehiculos; generacion={generation_ms:.3f} ms; reoptimizar {len(plans)} rutas secuencialmente={total_reopt_ms:.3f} ms"
    )
    assert generation_ms < 45000
    assert total_reopt_ms < 30000


def test_period_comparison_and_immutable_factor_snapshot(api, seed):
    config = configure(api, seed)
    previous = generate(api, seed)
    changed_vehicle = api.patch(
        f"/api/v1/vehicles/{seed['vehicle']['id']}", json={"emissions_per_km": 0.4}
    )
    assert changed_vehicle.status_code == 200
    config["emission_sources"][seed["vehicle"]["id"]] = (
        "Ficha de ensayo versión 2: 0.4 kg CO2/km"
    )
    assert api.put("/api/v1/sustainability/config", json=config).status_code == 200
    one = new_order(api, seed, code="NEXT-1", delivery_date="2026-10-27", lng=-77.03)
    two = new_order(api, seed, code="NEXT-2", delivery_date="2026-10-27", lng=-77.01)
    result = api.post(
        "/api/v1/routes/generate",
        json={
            **seed["plan"],
            "date": "2026-10-27",
            "order_ids": [one["id"], two["id"]],
        },
    )
    assert result.json()["valid"], result.text
    compared = report(api, start="2026-10-27", end="2026-10-27")
    assert compared["previous_summary"]["routes_count"] == 1
    assert compared["summary"]["routes_count"] == 1
    assert compared["comparison"]["emissions_change_kg"] == pytest.approx(
        round(previous["total_distance_km"] * 0.2, 3), abs=0.001
    )
    old = api.get(f"/api/v1/routes/{previous['id']}").json()
    assert old["environmental_basis"]["factor"] == 0.2
    assert "versión 2" not in old["environmental_basis"]["factor_source"]


def test_environmental_compliance_has_positive_and_negative_cases(api, seed):
    config = configure(api, seed)
    generate(api, seed)
    assert report(api)["routes"][0]["compliant"] is False
    config["route_emission_limit_kg"]["value"] = 100
    assert api.put("/api/v1/sustainability/config", json=config).status_code == 200
    assert report(api)["routes"][0]["compliant"] is True
    assert report(api)["summary"]["compliance_pct"] == 100


def test_demo_defaults_complete_finished_route_and_preserve_snapshot(api, seed):
    route = generate(api, seed)
    assert api.put(f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"}).status_code == 200
    for oid in seed["plan"]["order_ids"]:
        assert api.put(f"/api/v1/orders/{oid}/status", json={"status": "delivered"}).status_code == 200
    finished = api.put(f"/api/v1/routes/{route['id']}/status", json={"status": "finished"}).json()
    assert report(api, scope="executed")["summary"]["emissions_kg_co2"] is None
    response = api.post("/api/v1/sustainability/config/demo-defaults")
    assert response.status_code == 200, response.text
    assert response.json()["use_demo_defaults"] is True
    result = report(api, scope="executed")
    km = route["total_distance_km"]
    assert result["demonstration_data"] is True
    assert result["summary"]["emissions_kg_co2"] == pytest.approx(round(km * 0.2, 3))
    assert result["summary"]["total_cost_pen"] == pytest.approx(round(km / 10 * 5 + km * 0.25 + 2, 2))
    assert result["routes"][0]["basis"]["demonstration_fallback"] is True
    assert result["summary"]["completed_deliveries"] == 2
    assert api.get(f"/api/v1/routes/{route['id']}").json() == finished
    assert api.patch(f"/api/v1/vehicles/{seed['vehicle']['id']}", json={"emissions_per_km": 0.9}).status_code == 200
    assert report(api, scope="executed")["summary"]["emissions_kg_co2"] == result["summary"]["emissions_kg_co2"]
    exported = api.get("/api/v1/sustainability/export", params={"start": route["date"], "end": route["date"]})
    assert "Datos de demostración" in exported.text
    assert "DEMOSTRACIÓN" in exported.text


def test_demo_defaults_preserve_configured_values_and_are_idempotent(api, seed):
    config = configure(api, seed)
    config["additional_pen_per_route"]["value"] = 0
    assert api.put("/api/v1/sustainability/config", json=config).status_code == 200
    first = api.post("/api/v1/sustainability/config/demo-defaults").json()
    assert first["additional_pen_per_route"]["value"] == 0
    assert first["maintenance_pen_per_km"] == config["maintenance_pen_per_km"]
    assert first["fuel_prices_pen_per_l"]["diesel"] == config["fuel_prices_pen_per_l"]["diesel"]
    assert first["emission_sources"] == config["emission_sources"]
    assert first["offset_options"] == config["offset_options"]
    assert api.post("/api/v1/sustainability/config/demo-defaults").json() == first


def test_demo_fallback_can_be_disabled_and_does_not_invent_missing_distances(api, seed):
    route = generate(api, seed)
    config = api.post("/api/v1/sustainability/config/demo-defaults").json()
    assert report(api)["summary"]["emissions_kg_co2"] is not None
    config["use_demo_defaults"] = False
    assert api.put("/api/v1/sustainability/config", json=config).status_code == 200
    result = report(api)
    assert result["summary"]["emissions_kg_co2"] is None
    assert result["demonstration_data"] is True  # Illustrative prices remain identified.
    assert api.get(f"/api/v1/routes/{route['id']}").json() == route


def test_demo_defaults_do_not_claim_single_stop_zero_travel(api, seed):
    generate(api, seed, second=False)
    assert api.post("/api/v1/sustainability/config/demo-defaults").status_code == 200
    result = report(api)
    assert result["summary"]["distance_km"] is None
    assert result["summary"]["emissions_kg_co2"] is None


def test_driver_cannot_enable_demo_defaults(api, seed):
    api.headers["Authorization"] = "Bearer driver"
    assert api.post("/api/v1/sustainability/config/demo-defaults").status_code == 403


def test_database_rejects_orphan_order_route(api, seed):
    async def invalid_assignment():
        async with database.session_factory()() as session:
            with pytest.raises(IntegrityError):
                await session.execute(
                    update(Order)
                    .where(Order.id == UUID(seed["order"]["id"]))
                    .values(route_id=str(uuid4()))
                )
                await session.commit()
            await session.rollback()

    api.portal.call(invalid_assignment)
    assert api.get(f"/api/v1/orders/{seed['order']['id']}").json()["route_id"] is None
