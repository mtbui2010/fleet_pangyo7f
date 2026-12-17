# Changelog

## One world at a time
- `make run SIM=isaac` stops the MuJoCo world first and `make run SIM=mujoco` the Isaac one; `make stop` stops the world of its mode too.

## `make run SIM=mujoco`
- The shared MuJoCo world is `SIM=mujoco` (`SIM=world` still works); an Isaac run's card prints `SIM=isaac`. Needs robot_fleet with `SIM=mujoco`.

## `make run SIM=isaac`
- Starts the Isaac world, then the brains and the manager; `make stop SIM=isaac` stops them. `world_isaac.yaml` now uses the ports of `world.yaml`.

## The five-robot world on Isaac: `worlds/five_robots_7f/world_isaac.yaml`
- A second world file: the same robots, poses, walls and top-down camera with `engine: isaac`, ports 8442..8482 and camera 8492 (the MuJoCo file is unchanged). The world copy of omni300 declares its `issac` scene.
- Needs a gocart_robot whose Isaac scenes raise the casters. No fleet file points at it yet.

## Omni300 looks like its CAD in the five-robot world
- The world copy loads `omni_robot/sim/scenes/omni300_display.xml` (display mesh; collision, mass, map and motion as before, tested). Needs an omni_robot with that file.

## The Pangyo 7F world files live here
- `worlds/five_robots_7f` and `worlds/three_robots_7f` moved from robot_body (it ships only an example world now), with their test (`tests/test_five_robots_world.py`) and their docs (`worlds/README.md`).
- `FLEET_WORLD` points at `worlds/five_robots_7f/world.yaml` of this repo. Needs a robot_body with the same change.
