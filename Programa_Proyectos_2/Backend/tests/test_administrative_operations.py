from uuid import uuid4

import pytest


def plan(api, seed, second=False, dispatch=True):
    if second:
        body = {
            k: v for k, v in seed["order"].items() if k not in ("id", "delivered_at")
        }
        body.update(code="P-ADMIN-2", lng=-77.01)
        response = api.post("/api/v1/orders/", json=body)
        assert response.status_code == 201
        seed["plan"]["order_ids"].append(response.json()["id"])
    result = api.post("/api/v1/routes/generate", json=seed["plan"])
    assert result.json()["valid"], result.text
    route = result.json()["routes"][0]
    if dispatch:
        response = api.put(f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"})
        assert response.status_code == 200
        return response.json()
    return route


def remove(api, oid):
    return api.request(
        "DELETE",
        f"/api/v1/orders/{oid}/administrative",
        json={"reason": "Corrección autorizada de ensayo"},
    )


@pytest.mark.parametrize("role", ["admin", "operator"])
def test_staff_deletes_in_route_order_and_last_order_cancels_route(api, seed, role):
    route = plan(api, seed, second=True)
    api.headers["Authorization"] = f"Bearer {role}"
    first, second = seed["plan"]["order_ids"]
    response = remove(api, first)
    assert response.status_code == 200, response.text
    assert api.get(f"/api/v1/orders/{first}").status_code == 404
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert saved["status"] == "in_route" and saved["total_deliveries"] == 1
    assert saved["stops"][0]["orderId"] == second and saved["stops"][0]["order"] == 1
    assert saved["requires_reoptimization"]
    assert saved["environmental_basis"]["invalidated_by_administrative_change"]
    history = api.get(f"/api/v1/routes/{route['id']}/history").json()
    assert history[0]["result"]["action"] == "administrative_order_delete"
    assert len(history[0]["before"]["orders"]) == 2
    assert len(history[0]["after"]["orders"]) == 1
    response = remove(api, second)
    assert (
        response.status_code == 200 and response.json()["route_status"] == "cancelled"
    )
    saved = api.get(f"/api/v1/routes/{route['id']}").json()
    assert (
        saved["stops"] == []
        and saved["total_deliveries"] == saved["completed_deliveries"] == 0
    )
    assert len(api.get(f"/api/v1/routes/{route['id']}/history").json()) == 2


@pytest.mark.parametrize(
    "state",
    ["pending", "planned", "in_route", "delivered", "not_delivered", "cancelled"],
)
def test_administrative_edit_accepts_any_order_state_and_archives_previous_values(
    api, seed, state
):
    oid = seed["order"]["id"]
    if state in ("planned", "in_route", "delivered", "not_delivered"):
        route = plan(api, seed, dispatch=state != "planned")
        if state in ("delivered", "not_delivered"):
            assert (
                api.put(
                    f"/api/v1/orders/{oid}/status",
                    json={"status": state, "incident_reason": "Ensayo"},
                ).status_code
                == 200
            )
    elif state == "cancelled":
        assert (
            api.put(
                f"/api/v1/orders/{oid}/status", json={"status": "cancelled"}
            ).status_code
            == 200
        )
    original = api.get(f"/api/v1/orders/{oid}").json()
    response = api.patch(
        f"/api/v1/orders/{oid}/administrative",
        json={"reason": "Corrección de ensayo", "changes": {"weight_kg": 25}},
    )
    assert response.status_code == 200, response.text
    assert (
        response.json()["status"] == "pending" and response.json()["route_id"] is None
    )
    assert (
        response.json()["driver_id"] is None and response.json()["delivered_at"] is None
    )
    assert response.json()["weight_kg"] == 25
    if original["route_id"]:
        history = api.get(f"/api/v1/routes/{route['id']}/history").json()
        assert history[0]["before"]["orders"][0] == original
        assert history[0]["result"]["action"] == "administrative_order_edit"


def test_cancel_in_route_releases_only_uncompleted_orders_and_resources_can_replan(
    api, seed
):
    route = plan(api, seed, second=True)
    first, second = seed["plan"]["order_ids"]
    assert (
        api.put(
            f"/api/v1/orders/{first}/status", json={"status": "delivered"}
        ).status_code
        == 200
    )
    response = api.post(
        f"/api/v1/routes/{route['id']}/cancel",
        json={"reason": "Fin de operación de ensayo"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "cancelled"
    assert (
        response.json()["total_deliveries"]
        == response.json()["completed_deliveries"]
        == 1
    )
    processed = api.get(f"/api/v1/orders/{first}").json()
    assert processed["status"] == "delivered" and processed["route_id"] == route["id"]
    released = api.get(f"/api/v1/orders/{second}").json()
    assert released["status"] == "pending" and released["route_id"] is None
    assert (
        api.post(
            f"/api/v1/routes/{route['id']}/cancel", json={"reason": "Repetición"}
        ).json()["version"]
        == response.json()["version"]
    )
    assert len(api.get(f"/api/v1/routes/{route['id']}/history").json()) == 1
    generated = api.post(
        "/api/v1/routes/generate", json={**seed["plan"], "order_ids": [second]}
    )
    assert generated.json()["valid"], generated.text


@pytest.mark.parametrize(
    "path,method,body",
    [
        (
            "orders/{oid}/administrative",
            "PATCH",
            {"reason": "Ensayo", "changes": {"weight_kg": 25}},
        ),
        ("orders/{oid}/administrative", "DELETE", {"reason": "Ensayo"}),
        ("routes/{rid}/cancel", "POST", {"reason": "Ensayo"}),
    ],
)
def test_driver_cannot_use_administrative_operations(api, seed, path, method, body):
    route = plan(api, seed)
    api.headers["Authorization"] = "Bearer driver"
    response = api.request(
        method,
        "/api/v1/" + path.format(oid=seed["order"]["id"], rid=route["id"]),
        json=body,
    )
    assert response.status_code == 403


def test_invalid_edit_rolls_back_route_and_order(api, seed):
    route = plan(api, seed)
    oid = seed["order"]["id"]
    for changes in (
        {"status": "delivered"},
        {"time_window_end": "08:00"},
        {"route_id": str(uuid4())},
    ):
        response = api.patch(
            f"/api/v1/orders/{oid}/administrative",
            json={"reason": "Ensayo", "changes": changes},
        )
        assert response.status_code == 422, response.text
    assert api.get(f"/api/v1/routes/{route['id']}").json() == route
    assert api.get(f"/api/v1/orders/{oid}").json()["status"] == "in_route"
    assert api.get(f"/api/v1/routes/{route['id']}/history").json() == []


def test_administrative_operations_require_reason(api, seed):
    route = plan(api, seed)
    assert (
        api.request(
            "DELETE",
            f"/api/v1/orders/{seed['order']['id']}/administrative",
            json={"reason": " "},
        ).status_code
        == 422
    )
    assert api.post(f"/api/v1/routes/{route['id']}/cancel", json={}).status_code == 422
