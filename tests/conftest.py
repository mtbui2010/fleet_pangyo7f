import os
import sys

import pytest

# robot_fleet checkout (same default as the Makefile); set before the tests import it
sys.path.insert(0, os.environ.get("ROBOT_FLEET_DIR", "/media/cwroh-b/ws/workdir/robot_fleet"))


@pytest.fixture(autouse=True)
def dashboard_file(tmp_path, monkeypatch):
    """As robot_fleet/tests/conftest.py: an own (missing) api.local, and the test client counts as a local caller."""
    from robot_fleet import trusted_dashboards

    monkeypatch.setenv("FLEET_API_FILE", str(tmp_path / "api.local"))
    real = trusted_dashboards.is_local_address
    monkeypatch.setattr(trusted_dashboards, "is_local_address", lambda client: client == "testclient" or real(client))
    loop = trusted_dashboards.is_loopback_address
    monkeypatch.setattr(trusted_dashboards, "is_loopback_address", lambda client: client == "testclient" or loop(client))
