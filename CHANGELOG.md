# Changelog

## Omni300 looks like its CAD in the five-robot world
- The world copy loads `omni_robot/sim/scenes/omni300_display.xml` (display mesh; collision, mass, map and motion as before, tested). Needs an omni_robot with that file.

## The Pangyo 7F world files live here
- `worlds/five_robots_7f` and `worlds/three_robots_7f` moved from robot_body (it ships only an example world now), with their test (`tests/test_five_robots_world.py`) and their docs (`worlds/README.md`).
- `FLEET_WORLD` points at `worlds/five_robots_7f/world.yaml` of this repo. Needs a robot_body with the same change.
