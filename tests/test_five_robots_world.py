"""The world of this fleet (worlds/five_robots_7f): four GoCarts and an Omni300.

Static only: the world file is read, the plans are checked and the model is compiled in this process; no
world server, no port, no container. Every robot repo it names is read from beside this repo and the test is
skipped when one is absent (the suite does not depend on a sibling)."""
import dataclasses
import math
from collections import namedtuple
from pathlib import Path

import numpy as np
import pytest
import yaml

mujoco = pytest.importorskip("mujoco")

from robot_body.box.world_member import member_of_world  # noqa: E402
from robot_body.multiworld import compose  # noqa: E402
from robot_body.multiworld.plan import check_plans, read_config  # noqa: E402
from robot_body.ports.slots import WORLD_CAMERA_PORT, check_clash, ports_for  # noqa: E402
from robot_body.unified.driver import DriverError  # noqa: E402
from robot_body.unified.mujoco.base import occupancy_from_model  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
WORLDS = REPO / "worlds"  # robot_body is put on the path by conftest.py (ROBOT_BODY_DIR)
WORLD = WORLDS / "five_robots_7f" / "world.yaml"
SIBLINGS = REPO.parent  # the folder that holds the robot repos
# robot -> (variant, slot, service port, start pose x y); the poses are the fleet's (assumed there)
FIVE = {
    "omni300": ("omni300", 3, 8232, (6.15, 17.45)),
    "gocart180": ("gocart180", 4, 8242, (18.27, 4.60)),
    "gocart250": ("gocart250", 5, 8252, (17.57, 19.30)),
    "gocart1000": ("gocart1000", 6, 8262, (39.20, 9.85)),
    "gocart1500": ("gocart1500", 7, 8272, (3.20, 11.25)),
}
OMNI_COPY = WORLD.parent / "omni"


@pytest.fixture
def siblings(monkeypatch):
    """The robot repos beside this one are importable (a factory's driver class comes from them)."""
    for repo in ("gocart_robot", "omni_robot", "mir_robot"):
        if (SIBLINGS / repo).is_dir():
            monkeypatch.syspath_prepend(str(SIBLINGS / repo))


def need(*repos):
    """Skip the test when a robot repo is not beside this one."""
    for repo in repos:
        if not (SIBLINGS / repo).is_dir():
            pytest.skip(f"{repo} is not beside this repo")


@pytest.fixture
def five(siblings):
    """(plans, options) of the five-robot world, read as the launcher reads it."""
    need("gocart_robot", "omni_robot")
    return read_config(WORLD)


def by_name(plans):
    return {plan.name: plan for plan in plans}


def test_the_world_file_names_the_five_robots_and_no_mir(five):
    plans, _ = five
    assert sorted(by_name(plans)) == sorted(FIVE)
    assert not [plan for plan in plans if "mir" in plan.name.lower()]


def test_the_world_passes_the_launchers_static_checks(five):
    plans, options = five
    check_plans(plans, lidar_rays=bool(options.get("lidar_rays", False)))


def test_variant_slot_service_port_and_start_pose_of_each_robot(five):
    plans, _ = five
    named = by_name(plans)
    for name, (variant, slot, port, (x, y)) in FIVE.items():
        plan = named[name]
        assert plan.declaration.variant == variant
        assert (plan.slot, plan.port) == (slot, port)
        assert plan.pose == (x, y, 0.0, 0.0)  # yaw 0: a planar base keeps the frame's slide axes


def test_ports_are_the_registrys_and_do_not_clash(five):
    plans, _ = five
    assert check_clash({plan.name: plan.slot for plan in plans}) == []
    ports = [plan.port for plan in plans]
    assert len(set(ports)) == len(ports) and WORLD_CAMERA_PORT not in ports
    for plan in plans:
        # the service port is the slot's `issac` API port, as the three-robot world uses
        assert plan.port == ports_for(plan.slot, "humble", "issac").api
        # the slot's own mujoco API port stays free for that robot alone
        assert plan.port != ports_for(plan.slot, "humble", "mujoco").api


def test_the_five_scenes_share_one_timestep_and_one_set_of_options(five):
    plans, _ = five
    children = {plan.name: compose._child(plan) for plan in plans}  # noqa: SLF001  (the world's own read)
    # raises WorldRefused on a mixed timestep, option.* or visual.*
    step = compose.check_settings(plans, children)
    assert {spec.option.timestep for spec in children.values()} == {step}


def test_no_scene_is_copied_each_robot_runs_its_repos_own_scene(five):
    plans, _ = five
    for plan in plans:
        repo = "omni_robot" if plan.name == "omni300" else "gocart_robot"
        assert (SIBLINGS / repo).resolve() in plan.scene.resolve().parents, plan.name


def test_the_omni_copy_declares_holonomic_and_no_wheel_parameters():
    declared = yaml.safe_load((OMNI_COPY / "robot.yaml").read_text(encoding="utf-8"))
    base = declared["capabilities"]["base"]
    flag = base["holonomic"]
    assert flag["value"] is True and flag["source"] in {"sourced", "assumed"} and flag["ref"]
    assert "wheel_radius" not in base and "wheel_separation" not in base
    variant = yaml.safe_load((OMNI_COPY / "variants" / "omni300.yaml").read_text(encoding="utf-8"))
    assert "wheel_radius" not in variant["capabilities"]["base"]
    assert "wheel_separation" not in variant["capabilities"]["base"]


def test_the_omni_copy_differs_from_the_robot_repo_only_by_the_flag_the_map_and_the_scene_path():
    need("omni_robot")
    repo = yaml.safe_load((SIBLINGS / "omni_robot" / "robot.yaml").read_text(encoding="utf-8"))
    copy = yaml.safe_load((OMNI_COPY / "robot.yaml").read_text(encoding="utf-8"))
    # what the copy adds: the flag (a repo that declares it itself may word it as it likes) and the coarser map
    repo["capabilities"]["base"]["holonomic"] = copy["capabilities"]["base"]["holonomic"]
    repo["backends"]["mujoco"]["physics"]["map_resolution"] = 0.06
    assert copy == repo, "omni_robot/robot.yaml changed: copy it again and keep the two lines"
    repo_variant = yaml.safe_load((SIBLINGS / "omni_robot" / "variants" / "omni300.yaml").read_text(encoding="utf-8"))
    copy_variant = yaml.safe_load((OMNI_COPY / "variants" / "omni300.yaml").read_text(encoding="utf-8"))
    repo_variant["backends"] = copy_variant["backends"]  # the scene path is the only difference
    assert copy_variant == repo_variant


def test_the_loaded_omni_is_holonomic_and_the_gocarts_are_not(five):
    plans, _ = five
    for plan in plans:
        base = plan.declaration.capabilities["base"]
        if plan.name == "omni300":
            assert base["holonomic"] is True
            assert "wheel_radius" not in base and "wheel_separation" not in base
        else:
            assert not base.get("holonomic")
            assert base["wheel_radius"] and base["wheel_separation"]


def test_the_planners_map_of_the_7f_building_fits_its_cell_limit_at_the_declared_resolution(five):
    plans, options = five
    model, *_ = compose.build(plans, options.get("fragment"), options.get("floor"))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    for plan in plans:
        resolution = plan.declaration.backend.physics["map_resolution"]
        # 0.05 m would pass the planner's 1e6 cells for this building (1247076 measured): refused by name
        occupancy_from_model(model, data, resolution)
    with pytest.raises(DriverError, match="cells"):
        occupancy_from_model(model, data, 0.05)


def test_the_world_model_compiles_with_the_five_robots_in_it(five):
    plans, options = five
    model, lookups, tops, _step = compose.build(plans, options.get("fragment"), options.get("floor"))
    assert set(lookups) == set(FIVE) and set(tops) == set(FIVE)
    assert model.nbody > len(FIVE)


def test_the_box_finds_a_member_repo_for_the_world():
    need("gocart_robot")
    member = namedtuple("Member", "robot folder")
    # `exec --world` runs the world in the member that holds a declaration: here the gocart repo
    members = [member("mir", SIBLINGS / "mir_robot"), member("gocart", SIBLINGS / "gocart_robot")]
    assert member_of_world(members, WORLD) == "gocart"


def test_the_world_has_a_top_down_camera_over_all_start_poses(five):
    _, options = five
    camera = options["cameras"][0]
    assert camera["name"] == "topdown"
    pos = camera["pos"]
    # the picture covers +-half_h in y and +-half_w in x on the floor, straight down from pos
    half_h = pos[2] * math.tan(math.radians(camera["fovy"]) / 2)
    half_w = half_h * camera["width"] / camera["height"]
    for _variant, _slot, _port, (x, y) in FIVE.values():
        # one metre of room, so a robot at its start is wholly in the picture
        assert abs(x - pos[0]) < half_w - 1.0 and abs(y - pos[1]) < half_h - 1.0, (x, y)


@pytest.mark.parametrize("world", sorted(WORLDS.glob("*/world.yaml")), ids=lambda p: p.parent.name)
def test_every_world_in_worlds_reads_and_passes_the_static_checks(world, siblings):
    declared = yaml.safe_load(world.read_text(encoding="utf-8"))
    options = declared["world"]
    # every named file stays under the folder of the repos (the box mounts only that, at /workdir)
    named = [entry["declaration"] for entry in declared["robots"]] + [options["fragment"]]
    named += options.get("python_path", []) + ([options["places"]["file"]] if "places" in options else [])
    for path in named:
        assert not Path(path).is_absolute() and SIBLINGS in (world.parent / path).resolve().parents, path
    for entry in declared["robots"]:
        folder = (world.parent / entry["declaration"]).resolve().parent
        if not folder.is_dir():
            pytest.skip(f"{folder.name} is not beside this repo")
    plans, options = read_config(world)
    check_plans(plans, lidar_rays=bool(options.get("lidar_rays", False)))


def test_the_omni_looks_like_its_cad_and_the_world_physics_is_that_of_the_primitive_scene(five):
    plans, options = five
    omni = by_name(plans)["omni300"]
    # the same world with the omni's primitive scene: what the mesh must not change
    primitive = dataclasses.replace(omni, scene=omni.scene.with_name("omni300.xml"))
    plain_plans = tuple(primitive if plan is omni else plan for plan in plans)
    shown, plain = (compose.build(each, options.get("fragment"), options.get("floor"))[0] for each in (plans, plain_plans))

    def colliding(model):
        keep = (model.geom_contype != 0) | (model.geom_conaffinity != 0)
        return [array[keep] for array in (model.geom_type, model.geom_bodyid, model.geom_size, model.geom_pos,
                                          model.geom_quat, model.geom_contype, model.geom_conaffinity, model.geom_friction)]

    def driven(model):
        data = mujoco.MjData(model)
        data.ctrl[:] = 0.3  # every actuator of every robot
        for _ in range(500):
            mujoco.mj_step(model, data)
        return data.qpos

    meshes = [g for g in range(shown.ngeom)
              if shown.geom(g).name.startswith("omni_") and shown.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH]
    assert len(meshes) == 5  # the body and the four wheels
    assert not shown.geom_contype[meshes].any() and not shown.geom_conaffinity[meshes].any()
    assert shown.geom("omni_chassis").rgba[3] == 0  # the box stays for the physics, unseen
    assert all(np.array_equal(a, b) for a, b in zip(colliding(shown), colliding(plain), strict=True))
    for name in ("body_mass", "body_inertia", "body_ipos", "jnt_type", "jnt_axis", "dof_damping", "actuator_gainprm"):
        assert np.array_equal(getattr(shown, name), getattr(plain, name)), name
    assert np.array_equal(driven(shown), driven(plain))
    maps = []
    for model in (shown, plain):
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)
        maps.append(occupancy_from_model(model, data, omni.declaration.backend.physics["map_resolution"]))
    assert maps[0] == maps[1]


# ---- the Isaac twin (world_isaac.yaml) ---------------------------------------------------------------------------------

ISAAC = WORLD.with_name("world_isaac.yaml")
# service ports of the Isaac world, apart from the MuJoCo world's so that both can run at once
ISAAC_PORTS = {"omni300": 8442, "gocart180": 8452, "gocart250": 8462, "gocart1000": 8472, "gocart1500": 8482}


def test_the_isaac_world_is_the_same_world_on_other_ports():
    mujoco_world, isaac = (yaml.safe_load(path.read_text(encoding="utf-8")) for path in (WORLD, ISAAC))
    assert isaac["world"].pop("engine") == "isaac"
    cameras_port = isaac["world"].pop("cameras_port")
    assert isaac["world"] == mujoco_world["world"]
    for entry, original in zip(isaac["robots"], mujoco_world["robots"], strict=True):
        assert entry.pop("backend") == "issac" and entry.pop("driver_class").endswith("Driver")
        assert entry.pop("port") == ISAAC_PORTS[entry["name"]]
        original.pop("port")
        assert entry == original
    taken = {port for _, _, port, _ in FIVE.values()} | {WORLD_CAMERA_PORT}
    assert not taken & {*ISAAC_PORTS.values(), cameras_port}


def test_the_isaac_world_reads_with_the_isaac_scenes(siblings):
    need("gocart_robot", "omni_robot")
    plans, options = read_config(ISAAC)
    check_plans(plans, lidar_rays=bool(options.get("lidar_rays", False)))
    for plan in plans:
        scene = "omni300_display.xml" if plan.name == "omni300" else f"isaac/{plan.name}.xml"
        assert plan.scene.resolve().as_posix().endswith(f"sim/scenes/{scene}"), plan.name
