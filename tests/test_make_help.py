"""`make help` of this fleet tells how to run it (not the header of a shared makefile). No target runs."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_make_help_lists_the_run_modes():
    out = subprocess.run(["make", "-s", "help"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for word in ("SIM=mujoco", "SIM=isaac", "CONFIRM_REAL=1", "FLEET=1"):
        assert word in out
