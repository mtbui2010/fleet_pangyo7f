import os
import sys
from pathlib import Path

import pytest

# robot_fleet checkout: ROBOT_FLEET_DIR, else the sibling folder of this repo
FLEET_DIR = os.environ.get("ROBOT_FLEET_DIR") or str(Path(__file__).resolve().parents[2] / "robot_fleet")
sys.path.insert(0, FLEET_DIR)
# robot_body checkout (the world test): ROBOT_BODY_DIR, else the sibling folder
sys.path.append(os.environ.get("ROBOT_BODY_DIR") or str(Path(__file__).resolve().parents[2] / "robot_body"))


@pytest.fixture(autouse=True)
def dashboard_file(tmp_path, monkeypatch):
    """As robot_fleet/tests/conftest.py: an own (missing) api.local, and the test client counts as a local caller."""
    try:
        from robot_fleet import trusted_dashboards
    except ImportError:  # a python without the manager's libraries (the mujoco one of the world test)
        return

    monkeypatch.setenv("FLEET_API_FILE", str(tmp_path / "api.local"))
    real = trusted_dashboards.is_local_address
    monkeypatch.setattr(trusted_dashboards, "is_local_address", lambda client: client == "testclient" or real(client))
    loop = trusted_dashboards.is_loopback_address
    monkeypatch.setattr(trusted_dashboards, "is_loopback_address", lambda client: client == "testclient" or loop(client))
