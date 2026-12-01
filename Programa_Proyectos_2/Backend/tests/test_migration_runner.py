import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
runner = runpy.run_path(str(ROOT / "scripts/apply-sprint4-migrations.py"))
already_present = runner["migration_already_present"]
CONTENT = (ROOT / "Frontend/supabase/migrations/20261026151000_data_constraints.sql").read_text(encoding="utf-8")


def test_original_replaced_fk_does_not_mean_migration_is_partial():
    assert not already_present(CONTENT, {"orders_client_id_fkey"})


def test_partial_new_constraints_are_rejected():
    with pytest.raises(RuntimeError, match="parcialmente"):
        already_present(CONTENT, {"orders_client_id_fkey", "vehicle_capacity"})


def test_all_new_constraints_mark_migration_present():
    import re

    names = set(re.findall(r"ADD CONSTRAINT\s+(\w+)", CONTENT))
    assert already_present(CONTENT, names)


def test_security_migration_always_runs_to_restore_expected_permissions():
    assert not already_present("REVOKE ALL ON public.routes FROM authenticated", set())
