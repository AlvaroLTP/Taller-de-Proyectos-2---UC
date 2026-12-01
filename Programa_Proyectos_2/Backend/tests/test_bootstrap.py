from uuid import UUID, uuid4

import pytest
from sqlalchemy.dialects import postgresql

from app.api.routes.bootstrap import ALL_RESOURCES, postgres_snapshot_statement
from app.core import database
from app.core.security import CurrentUser
from app.models import Profile


def test_bootstrap_matches_existing_endpoints_without_environmental_report(api, seed):
    response = api.get("/api/v1/bootstrap")
    assert response.status_code == 200, response.text
    result = response.json()
    for name in ALL_RESOURCES:
        assert result[name] == api.get(f"/api/v1/{name}/").json()
    assert "metrics" not in result
    assert "data;dur=" in response.headers["server-timing"]
    assert response.headers["cache-control"] == "no-store"


def test_bootstrap_limits_reads_to_requested_resources(api, seed):
    assert api.get(
        "/api/v1/bootstrap", params={"resources": "orders,routes"}
    ).json().keys() == {"orders", "routes"}
    assert api.get(
        "/api/v1/bootstrap", params={"resources": "drivers,drivers"}
    ).json().keys() == {"drivers"}


@pytest.mark.parametrize(
    "resources", ["", "profiles", "users", "orders,auth.users", "orders,,routes"]
)
def test_bootstrap_rejects_unknown_resources(api, resources):
    assert (
        api.get("/api/v1/bootstrap", params={"resources": resources}).status_code == 422
    )


def test_bootstrap_requires_authentication(api):
    api.headers.pop("Authorization")
    assert api.get("/api/v1/bootstrap").status_code == 401


def test_driver_bootstrap_is_scoped_and_does_not_disclose_other_accounts(api, seed):
    second = api.post(
        "/api/v1/drivers/",
        json={
            "name": "Otro",
            "dni": "87654321",
            "phone": "999111222",
            "license": "OTHER-BOOT",
        },
    ).json()

    async def account():
        async with database.session_factory()() as db:
            db.add(
                Profile(
                    id=uuid4(), driver_id=UUID(second["id"]), role="driver", name="Otro"
                )
            )
            await db.commit()

    api.portal.call(account)
    api.headers["Authorization"] = "Bearer driver"
    result = api.get("/api/v1/bootstrap").json()
    assert [d["id"] for d in result["drivers"]] == [seed["driver"]["id"]]
    assert result["notifications"] == []
    assert (
        result["vehicles"]
        == result["orders"]
        == result["routes"]
        == result["clients"]
        == []
    )
    for name in ALL_RESOURCES:
        assert result[name] == api.get(f"/api/v1/{name}/").json()


def test_postgres_bootstrap_is_one_statement_with_driver_filters():
    actor = CurrentUser(id=uuid4(), role="driver", driver_id=uuid4())
    statement = postgres_snapshot_statement(actor, ALL_RESOURCES)
    sql = str(statement.compile(dialect=postgresql.dialect()))
    assert ";" not in sql
    assert "jsonb_agg" in sql
    assert "orders.driver_id =" in sql
    assert "routes.driver_id =" in sql
    assert "drivers.id =" in sql
    assert "auth.users" not in sql
    assert str(actor.driver_id) not in sql  # Driver identity is a bound parameter.


def test_large_bootstrap_is_compressed(api, seed):
    response = api.get("/api/v1/bootstrap", headers={"Accept-Encoding": "gzip"})
    assert response.status_code == 200
    assert response.headers["content-encoding"] == "gzip"
    assert response.json()["orders"][0]["id"] == seed["order"]["id"]


def test_postgres_projection_excludes_internal_columns():
    actor = CurrentUser(id=uuid4(), role="admin")
    statement = postgres_snapshot_statement(actor, ["vehicles", "drivers", "clients", "orders", "routes"])
    sql = str(statement.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))
    assert "'created_at'" not in sql
    assert "to_jsonb(" not in sql
    assert "'account_user_id'" in sql
