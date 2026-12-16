# Worlds of this fleet (robot_body world files)

Moved here from robot_body, which ships only an example world. The file format, the refusals and the make goals are
in robot_body `docs/multi_world.md`. All paths are relative to the world file, so they work on the host and under
`/workdir` in the box. `three_robots_7f` (mir250, gocart180, gocart250; needs `mir_robot`) is the older world; this
fleet does not use it, but the five-robot world uses its wall fragment.

Run the tests: `ROBOT_BODY_DIR=<robot_body> MUJOCO_GL=egl <python with mujoco> -m pytest tests/test_five_robots_world.py`

## The five-robot Pangyo 7F world (`worlds/five_robots_7f/world.yaml`)

The world of this fleet (`make run SIM=world`): `gocart180`, `gocart250`, `gocart1000`, `gocart1500` and
`omni300` (no MiR) on the 7F floor, with the top-down camera `topdown` (x -4..52, y 0..24 m, all five start poses and the goals inside).
For the pictures only (no physics change): each robot entry has `camera_views: {overview: {pos, lookat, fovy, width, height}}`
(robot frame, MuJoCo engine only) that puts the robot's own overview camera almost above it, over the walls, at 640 x 480; the
shared wall fragment carries an even fill light, and in a world whose fragment has a light the robots' own room
lamps are removed.
It sits beside `worlds/three_robots_7f` and uses that world's wall fragment (`../three_robots_7f/floor7f_visible.xml`).

| robot | variant | slot | service port | start pose x, y (m), yaw 0 | prefix |
|---|---|---|---|---|---|
| `omni300` | omni300 | 3 | 8232 | 6.15, 17.45 | `omni_` |
| `gocart180` | gocart180 | 4 | 8242 | 18.27, 4.60 | `g180_` |
| `gocart250` | gocart250 | 5 | 8252 | 17.57, 19.30 | `g250_` |
| `gocart1000` | gocart1000 | 6 | 8262 | 39.20, 9.85 | `g1000_` |
| `gocart1500` | gocart1500 | 7 | 8272 | 3.20, 11.25 | `g1500_` |

- **Ports.** Each port is the slot's `issac` API port (`python -m robot_body.ports show --slot S --distro humble --mode issac`),
  the same rule as the g180 and g250 of the three-robot world; the slot's own mujoco port stays free. The fleet's manager-side
  API port of a robot is this + 100 (8332, 8342, ...). The camera is `cam=8199`. Start poses are the fleet's (all assumed there).
- **No scene is copied.** The four GoCarts use `gocart_robot/robot.yaml` (commit 54599cc: CAD figures, variants gocart1000
  and gocart1500) and the Omni its own `omni_robot/sim/scenes/omni300.xml` (commit 8cca4ba). Those five scenes already agree
  on timestep (0.002), `<option>` and `<visual>` (checked through `compose.check_settings`), so nothing is refused as `mixed
  timestep`. The refusal of the holonomic section above comes from the older GoCart copies of `worlds/three_robots_7f`
  (timestep 0.005, elliptic cone, `<visual>`), which this world does not use; it also gives each robot the physics its own
  repo tested alone. A change of timestep or options in one repo's scene is refused by name when the world is read.
- **One world-side copy: the omni declaration** (`omni/robot.yaml`, `omni/variants/omni300.yaml`; the variant only points at
  the repo's scene). It differs from `omni_robot` in two lines and nothing else (a test compares the files):
  `capabilities.base.holonomic: {value: true, source: assumed, ref: "declared in omni_robot, 4 mecanum wheels in the CAD"}`
  (no `wheel_radius` / `wheel_separation`: it never had them, and both with the flag are refused), and
  `map_resolution` 0.06 instead of 0.05: the planner's map of this building at 0.05 m has 1 247 076 cells, over its limit of
  1 000 000, and a `navigate` would fail; at 0.06 it has 865 890 (the GoCart declaration already says 0.06). When
  `omni_robot` declares the flag and the resolution itself, point the world at its `robot.yaml` and drop `omni/`.
- **In the box.** `exec --world` runs a world in the member repo that holds a declaration of it; here that is `gocart_robot`
  (the first robot after the omni copy), tested with `member_of_world` and made-up members; `python -m robot_body.box member`
  itself could not be run: it refused the box plan because `aiworker` is declared by two repos (a worktree beside the repo).
- Tests: `tests/test_five_robots_world.py` (file read, `check_plans`, slots and ports against the registry, equal
  timestep, `option.*` and `visual.*` through `compose.check_settings`, repo scenes used as they are, the omni flag and the
  omni copy against the repo, the model compiles, the planner's map builds, the box member, the camera covers the start
  poses; and every world in `worlds/` reads, passes `check_plans` and names only files beside this repo). The tests read the sibling repos for their driver
  classes and skip when one is absent.
- **`make run SIM=world`.** The Makefile sets `FLEET_WORLD` to this file and calls `make -C robot_body run-world`
  (robot_fleet's default `site/world.yaml` is a layout file, not this format). The repos `gocart_robot`, `omni_robot`,
  `pangyo_7f_world`, `robot_body` and this one must be beside each other (in the box: under `/workdir`).
  The world itself runs in the venv of the member (`gocart_venv`); `/envs/omni_venv` is only the python of the fleet's omni
  brain (site.yaml `box.python`), and on 2026-12-16 it was not in `sim_humble` (`/envs` held aiworker, gocart, issac, mir,
  mujoco).
- Not run: a world server, the box, the fleet, a drive of any robot: only the static checks above. Five robots in the 7F
  building, the three-robot world's real-time factor and the stability of the ellipsoid-wheel CAD scenes beside each other
  have not been stepped or timed.

## The same world on Isaac (`worlds/five_robots_7f/world_isaac.yaml`)

`engine: isaac`, service ports 8442 (omni300), 8452, 8462, 8472, 8482 (GoCarts 180..1500), camera 8492, so the MuJoCo
world can stay up. Needs the box `sim_jazzy` with a free GPU:
`make -C ../robot_body run-world IN=box WORLD=$PWD/worlds/five_robots_7f/world_isaac.yaml OMNI_KIT_ACCEPT_EULA=YES`

- Run once 2026-12-17 (started with `box exec`, the unmerged caster fix of gocart_robot): parity 334 / 0, real-time
  factor 1.0, 2865 MiB GPU memory, 11 cameras at 3 Hz, all five moved. Turns of the GoCarts and straight moves of the
  1000 / 1500 overshoot (`timeout`); `front_cam` pictures are very dark.
- Not run: the `make` line above, the fleet or its brains against these ports, `navigate` on the map.
