import json
from uuid import UUID, uuid4

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from app.core import database
from app.models import Profile
from app.services import driver_account_service as service

ACCOUNT = {"email": "chofer@example.test", "password": "Clave solo ensayo 123!"}
DRIVER = {
    "name": "Chofer cuenta",
    "dni": "87654321",
    "phone": "999111222",
    "license": "CUENTA-TEST",
}


@pytest.fixture
def auth_admin(monkeypatch):
    monkeypatch.setattr(service.settings, "SUPABASE_URL", "https://issuer.invalid")
    monkeypatch.setattr(
        service.settings, "SUPABASE_SERVICE_ROLE_KEY", SecretStr("private-fixture-key")
    )
    original = httpx.AsyncClient
    state = {
        "uid": uuid4(),
        "status": 200,
        "code": "",
        "created": [],
        "deleted": [],
        "delete_status": 200,
    }

    def handle(request):
        assert request.headers["authorization"] == "Bearer private-fixture-key"
        if request.method == "POST":
            state["created"].append(request)
            return httpx.Response(
                state["status"], json={"id": str(state["uid"]), "code": state["code"]}
            )
        assert request.method == "DELETE"
        state["deleted"].append(request.url.path)
        return httpx.Response(state["delete_status"], json={})

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kw: original(transport=httpx.MockTransport(handle), **kw),
    )
    return state


def linked_profile(api, uid):
    async def read():
        async with database.session_factory()() as db:
            row = await db.get(Profile, uid)
            return (
                {"role": row.role, "driver_id": str(row.driver_id), "name": row.name}
                if row
                else None
            )

    return api.portal.call(read)


def test_admin_creates_driver_and_login_without_returning_password(api, auth_admin):
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    assert response.status_code == 201, response.text
    driver = response.json()
    assert driver["account_user_id"] == str(auth_admin["uid"])
    assert "password" not in response.text and ACCOUNT["password"] not in response.text
    assert linked_profile(api, auth_admin["uid"]) == {
        "role": "driver",
        "driver_id": driver["id"],
        "name": DRIVER["name"],
    }
    assert api.get("/api/v1/drivers/").json()[0]["account_user_id"] == str(
        auth_admin["uid"]
    )
    assert api.headers["Authorization"] == "Bearer admin"
    assert not auth_admin["deleted"]


def test_email_normalized_and_password_whitespace_preserved(api, auth_admin):
    password = "  Clave de ensayo 123!  "
    response = api.post(
        "/api/v1/drivers/",
        json={
            **DRIVER,
            "account": {"email": "  Chofer@EXAMPLE.test  ", "password": password},
        },
    )
    assert response.status_code == 201, response.text
    payload = json.loads(auth_admin["created"][0].content)
    assert payload["email"] == "chofer@example.test"
    assert payload["password"] == password
    assert payload["email_confirm"] is True
    assert payload["user_metadata"] == {"name": DRIVER["name"]}


@pytest.mark.parametrize("status,expected", [(401, 503), (500, 503), (422, 422)])
def test_provider_errors_do_not_save_driver_or_expose_credentials(
    api, auth_admin, status, expected
):
    auth_admin["status"] = status
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    assert response.status_code == expected
    assert ACCOUNT["password"] not in response.text
    assert "private-fixture-key" not in response.text
    assert api.get("/api/v1/drivers/").json() == []
    assert not auth_admin["deleted"]


def test_existing_driver_gets_login_and_cannot_get_second_account(
    api, seed, auth_admin
):
    path = f"/api/v1/drivers/{seed['driver']['id']}/account"
    response = api.post(path, json=ACCOUNT)
    assert response.status_code == 201, response.text
    assert response.json()["id"] == seed["driver"]["id"]
    assert (
        api.post(path, json={**ACCOUNT, "email": "other@example.test"}).status_code
        == 409
    )
    assert len(auth_admin["created"]) == 1


@pytest.mark.parametrize("role", ["operator", "driver"])
def test_non_admin_cannot_provision_login(api, seed, auth_admin, role):
    api.headers["Authorization"] = f"Bearer {role}"
    assert (
        api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT}).status_code
        == 403
    )
    assert (
        api.post(
            f"/api/v1/drivers/{seed['driver']['id']}/account", json=ACCOUNT
        ).status_code
        == 403
    )
    assert not auth_admin["created"]


def test_duplicate_email_rolls_back_new_driver_and_preserves_existing_auth(
    api, auth_admin
):
    auth_admin.update(status=422, code="email_exists")
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    assert response.status_code == 409
    assert api.get("/api/v1/drivers/").json() == []
    assert not auth_admin["deleted"]


def test_duplicate_dni_does_not_create_auth_user(api, seed, auth_admin):
    response = api.post(
        "/api/v1/drivers/",
        json={**DRIVER, "dni": seed["driver"]["dni"], "account": ACCOUNT},
    )
    assert response.status_code == 409
    assert not auth_admin["created"]


def test_missing_admin_key_has_actionable_error_and_no_driver_created(api, monkeypatch):
    monkeypatch.setattr(service.settings, "SUPABASE_SERVICE_ROLE_KEY", SecretStr(""))
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    assert response.status_code == 503
    assert "SUPABASE_SERVICE_ROLE_KEY" in response.json()["detail"]
    assert api.get("/api/v1/drivers/").json() == []


@pytest.mark.parametrize(
    "updates",
    [
        {"password": "tiny"},
        {"email": "invalid"},
        {"password": "x" * 129},
        {"role": "admin"},
    ],
)
def test_invalid_credentials_never_echo_password(api, auth_admin, updates):
    account = {**ACCOUNT, **updates}
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": account})
    assert response.status_code == 422
    assert account["password"] not in response.text
    assert not auth_admin["created"]


def test_driver_validation_error_does_not_echo_nested_password(api, auth_admin):
    response = api.post(
        "/api/v1/drivers/",
        json={
            **DRIVER,
            "shift_start": "16:00",
            "shift_end": "08:00",
            "account": ACCOUNT,
        },
    )
    assert response.status_code == 422
    assert ACCOUNT["password"] not in response.text
    assert not auth_admin["created"]


@pytest.mark.parametrize("delete_status", [200, 503])
def test_link_failure_rolls_back_and_compensates_only_new_identity(
    api, auth_admin, delete_status
):
    auth_admin["delete_status"] = delete_status

    def fail(*_):
        raise IntegrityError("test profile failure", {}, Exception("fixture"))

    event.listen(Profile, "before_insert", fail)
    try:
        response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    finally:
        event.remove(Profile, "before_insert", fail)
    assert response.status_code == (409 if delete_status == 200 else 503), response.text
    assert api.get("/api/v1/drivers/").json() == []
    assert auth_admin["deleted"] == [f"/auth/v1/admin/users/{auth_admin['uid']}"]
    assert linked_profile(api, auth_admin["uid"]) is None


def test_new_driver_can_access_only_their_assigned_records(api, seed, auth_admin):
    response = api.post("/api/v1/drivers/", json={**DRIVER, "account": ACCOUNT})
    assert response.status_code == 201
    uid = auth_admin["uid"]
    from app.core.security import CurrentUser

    api.users["created_driver"] = CurrentUser(
        id=uid, role="driver", driver_id=UUID(response.json()["id"])
    )
    api.headers["Authorization"] = "Bearer created_driver"
    assert len(api.get("/api/v1/drivers/").json()) == 1
    assert api.get(f"/api/v1/drivers/{seed['driver']['id']}").status_code == 404
    assert api.get("/api/v1/orders/").json() == []
