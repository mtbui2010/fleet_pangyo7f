# fleet_pangyo7f

A fleet of five simulated robots on the Pangyo 7F map, for `robot_fleet`, made by `make fleet`. Robots: see `make list`.

## How to run

1. Start the fleet (the manager listens on `:8100`):
   - `make run SIM=mujoco`: one MuJoCo world on the host; the five agents (brains) run in the box `sim_humble`.
   - `make run SIM=isaac OMNI_KIT_ACCEPT_EULA=YES`: the Isaac world in the box `sim_jazzy`. It needs a free GPU; do not train while it runs.
   - `make run SIM=procs`: a simulator process per robot (each robot repo's own `make run SIM=mujoco`).
   - `make run CONFIRM_REAL=1`: the REAL fleet (only the manager starts); refused when a real robot meets `approval: auto`.
2. Check: `make status` (asks the manager on `:8100`).
3. Open the dashboard: in the `robotapp` repo run `make run FLEET=1` (defaults `FLEET_PORT=8100`, `FLEET_NAME=fleet`), then open http://localhost:3007 and pick the fleet.
   `FLEET=1` exists after robotapp has the branch `fleet-switch`; until then use `NEXT_PUBLIC_FLEET_URL=http://127.0.0.1:8100 make run`.
4. Stop: `make stop SIM=<same mode as run>`.

Notes (from `Makefile`, `site/`, `worlds/`):
- `make run SIM=mujoco` first runs `isaac-world-clear`, which stops the Isaac world in the box `sim_jazzy`. `make run SIM=isaac` stops the MuJoCo world on the host first. Only ONE world runs at a time (same ports).
- Ports: world services `8232..8272` (`worlds/five_robots_7f/world.yaml`: 8232, 8242, 8252, 8262, 8272); agents `8332..8372` (= service port + 100, `site/robots.mk`: 8332, 8342, 8352, 8362, 8372); manager `8100`.
- With `SIM=mujoco` the world runs on the host and the five agents run in the box (`box:` in `site/site.yaml`).
- `make stop SIM=mujoco` also stops the MuJoCo world on the host (`mujoco-world-stop`); `make stop SIM=isaac` stops the Isaac world.

- `fleet.yaml`: what the manager loads (robots, logical places, policy). `site/`: the site layer (`site.yaml`) and one file per robot.
- `make run SIM=procs` (a simulator process per robot) or `SIM=mujoco` (one shared world), then the manager.
- `make run CONFIRM_REAL=1`: the REAL fleet. It needs `CONFIRM_REAL=1` and is refused when a real robot meets `approval: auto`.
- `worlds/`: the robot_body world files of `SIM=mujoco` (`five_robots_7f`, used; `three_robots_7f`, older): `worlds/README.md`.
- `make list | add | edit ID=x | delete ID=x`: change the robots; a running manager gets the same change (409 puts the files back).
- `make status | logs | stop | terminate PORT=8100`.

Docs: robot_fleet/docs/make_fleet.md. The fleet never moves a robot itself.

## Robots (slot, ports, start pose, goal)

Slot and ROS domain come from `python -m robot_body.ports show` (slots 3..7 pass `ports check`). The brain `api` port is the thin-service port + 100
(the pattern of the earlier fleet: 8322 / 8342 / 8352); the thin service is the table's `api` port + 1 (8222 / 8242 / 8252 before).
Poses are `assumed`, in the frame `pangyo_7f`, yaw 0. Clearance = distance to the nearest wall or unknown pixel on
`pangyo_7f_world/map/floor7f.pgm` (0.05 m per pixel, distance transform). Need = `footprint_radius` (the variant file, `assumed`) + 0.2 m margin (assumed).

| robot | repo / variant | slot | api / service | start pose (clearance) | goal place (clearance, need) |
|---|---|---|---|---|---|
| gocart180 | gocart_robot / gocart180 | 4 | 8342 / 8242 | 18.27 4.60 (1.30; unchanged, door_front_04) | door_front_02 (1.10, 0.65) |
| gocart250 | gocart_robot / gocart250 | 5 | 8352 / 8252 | 17.57 19.30 (1.25; unchanged, door_front_07) | door_front_01 (1.39, 0.79) |
| gocart1000 | gocart_robot / gocart1000 | 6 | 8362 / 8262 | 39.20 9.85 (1.63) | hall_02 (1.18, 1.01) |
| gocart1500 | gocart_robot / gocart1500 | 7 | 8372 / 8272 | 3.20 11.25 (4.32) | hall_01 (1.20, 1.07) |
| omni300 | omni_robot / omni300 | 3 | 8332 / 8232 | 6.15 17.45 (2.85) | door_front_06 (1.31, 0.87) |

How the new poses were chosen: every start and goal lies in one free region of the map after the walls are grown by the robot's need
(for the two big gocarts 1.01 and 1.07 m), so each robot has a route to its goal. Starts are in the wide west hall (gocart1500, omni300) and the
east hall (gocart1000). The shortest route of each robot on the grown map was computed; the closest approach of any two routes is 2.79 m
(gocart1500 / omni300, radii sum 1.54 m), then 3.73 m (gocart180 / gocart1500) and 5.25 m (gocart250 / gocart1000). This is a static check: it knows
nothing about timing or the planners' own paths. The door_front_04 pocket is reachable only for gocart180 and gocart250 (too narrow for the big ones): do not start a big robot there.
The map is the 2D slice (walls 0.2-1.5 m high); the MuJoCo world has its own walls from the same model: nothing was run.

## Goal set (`presets.json`, Quick tasks in the dashboard)

- **`default`**: one plan per robot, all five in parallel (`[` ... `]`): the table above. It parses with `robot_fleet.preset_text.parse`.
- The steps use the one motion skill `goto` (`goto::door_front_02`; robot_body removed `goto_place`). `tests/test_presets.py` runs the text through the manager's
  `POST /fleet/presets/check` with fake robots (`ROBOT_FLEET_DIR=<robot_fleet checkout> python -m pytest tests`); no live service is called.
- `door_front_02`, `door_front_01`, `door_front_06` are `exclusive` (doors: one robot at a time). Every robot maps all five logical places to the same ids.
- The old `known_failing` set (gocart250 -> door_front_02 ended `blocked`, base done 0.109 m short of the 0.04 m `position_tolerance`) is dropped: it was
  measured in the three-robot fleet (2026-12-15), before the CAD-based scenes of gocart_robot (commit 54599cc) were used here, so it may no longer hold.
  Run it again before writing such a set back.
- The earlier measured pass (mir250 / gocart180 / gocart250, final distance about 0.03 m) is also not valid for this fleet.

## Known gaps (nothing of this fleet was run)

- gocart_robot maps only `door_front_02`, `door_front_01` and `hall_02` (`WORLD.env_places` in its `skill_configs_override.json`): a goal to `hall_01` or `door_front_06`
  ends `absent` for gocart1500 and omni300 until that repo maps them. omni_robot has no `WORLD` or `MAP` at all (only `spot_a`, `spot_b`): `goto` to any Pangyo place ends `absent`.
- `site/world.yaml` is `assumed` and not in robot_body's world format; the older world file `worlds/three_robots_7f/world.yaml` still has three robots (mir250 included); the fleet does not use it.
- `site/site.yaml` `box.python` got `omni_robot: /envs/omni_venv/bin/python`: the name follows the `<robot>_venv` rule of robot_body, `assumed`, not checked in the box.
