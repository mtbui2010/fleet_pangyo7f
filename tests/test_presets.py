"""presets.json of this fleet passes the manager's own preset check (POST /fleet/presets/check) with fake robots.

No service is called: robot_fleet's FakeSpoke answers the plan check, the route is the real one (TestClient).
Run: ROBOT_FLEET_DIR=<robot_fleet checkout> python -m pytest tests
"""

import json
from pathlib import Path

from starlette.testclient import TestClient

from robot_fleet.api import create_app          # on the path through tests/conftest.py (ROBOT_FLEET_DIR)
from robot_fleet.config import load
from robot_fleet.events import EventHub
from robot_fleet.fakes import FakeSpoke
from robot_fleet.locks import LockTable
from robot_fleet.orchestrator import Orchestrator
from robot_fleet.registry import Registry
from robot_fleet.scheduler import Scheduler

ROOT = Path(__file__).resolve().parents[1]

OLD_NAMES = ("goto_place", "move_relative", "rotate_to", "wait_at_door")


def _default_text() -> str:
    presets = json.loads((ROOT / "presets.json").read_text())["presets"]
    return next(p["text"] for p in presets if p["name"] == "default")


def _orchestrator():
    cfg = load(ROOT / "fleet.yaml")
    spokes = {r.id: FakeSpoke(r.id) for r in cfg.robots}
    return Orchestrator(cfg, Registry(cfg, spokes), Scheduler(cfg), LockTable(), EventHub()), spokes


def test_no_preset_uses_an_old_motion_skill_name():
    text = (ROOT / "presets.json").read_text()
    assert not [name for name in OLD_NAMES if name in text]


def test_the_default_preset_reads_goto_and_passes_the_manager_check():
    text = _default_text()
    assert "goto::door_front_02" in text and "goto::hall_01" in text
    orch, spokes = _orchestrator()
    with TestClient(create_app(orch)) as client:
        report = client.post("/fleet/presets/check", json={"text": text}).json()
    assert report.get("ok") and report["errors"] == [], report
    assert [p["status"] for p in report["plans"]] == ["ok"] * 5
    assert [p["steps"] for p in report["plans"]] == [
        ["goto::door_front_02"], ["goto::door_front_01"], ["goto::hall_02"], ["goto::hall_01"], ["goto::door_front_06"]]
    assert [r for r, s in spokes.items() if ("check_plan", "goto::hall_02") in s.calls] == ["gocart1000"]
