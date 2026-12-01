def test_list_orders(api, seed):
    response = api.get("/api/v1/orders/")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_pending_unassigned_order_can_be_edited_and_deleted(api, seed):
    path = "/api/v1/orders/" + seed["order"]["id"]
    changed = api.patch(path, json={"weight_kg": 25})
    assert changed.status_code == 200
    assert changed.json()["weight_kg"] == 25
    assert api.delete(path).status_code == 200
    assert api.get(path).status_code == 404


def test_in_route_order_rejection_explains_current_state_and_preserves_order(api, seed):
    route = api.post("/api/v1/routes/generate", json=seed["plan"]).json()["routes"][0]
    assert api.put(f"/api/v1/routes/{route['id']}/status", json={"status": "in_route"}).status_code == 200
    path = "/api/v1/orders/" + seed["order"]["id"]
    for response in (api.patch(path, json={"weight_kg": 25}), api.delete(path)):
        assert response.status_code == 409
        assert "está en ruta" in response.json()["detail"]
    saved = api.get(path).json()
    assert saved["status"] == "in_route" and saved["route_id"] == route["id"]
    assert saved["weight_kg"] == seed["order"]["weight_kg"]
