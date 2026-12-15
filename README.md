# fleet_pangyo7f

A fleet of robots for `robot_fleet`, made by `make fleet`. Robots: see `make list`.

- `fleet.yaml`: what the manager loads (robots, logical places, policy). `site/`: the site layer (`site.yaml`) and one file per robot.
- `make run SIM=procs` (a simulator process per robot) or `SIM=world` (one shared world), then the manager.
- `make run CONFIRM_REAL=1`: the REAL fleet. It needs `CONFIRM_REAL=1` and is refused when a real robot meets `approval: auto`.
- `make list | add | edit ID=x | delete ID=x`: change the robots; a running manager gets the same change (409 puts the files back).
- `make status | logs | stop | terminate PORT=8100`.

Docs: robot_fleet/docs/make_fleet.md. The fleet never moves a robot itself.

## Goal sets (`presets.json`, Quick tasks in the dashboard)

- **`default`** (the set that passes): mir250 -> hall_02, gocart180 -> door_front_02, gocart250 -> door_front_01.
  From spawn, all three at once through the manager: all `done`, final distance 0.03 / 0.04 / 0.01-0.02 m (two runs, 2026-12-15).
- **`known_failing`** (the original set, kept on purpose): mir250 -> hall_02, gocart180 -> door_front_01, gocart250 -> door_front_02.
  gocart250 cannot reach door_front_02: its base reports done 0.109 m short, the skill needs 0.04 m
  (`gocart_robot/robot.yaml:23`, `position_tolerance`, source `assumed`), so the run ends `blocked`; it fails the same alone and with the other robots.
  This may change when the CAD-based scenes land.
- Only three places exist for these robots (`door_front_02`, `door_front_01`, `hall_02`: `skill_configs_override.json` `env_places` of each robot repo);
  a goal to any other place (for example `hall_03`) ends `absent`.
- mir250 -> door_front_02 from spawn also fails (`nothing moves any more`, cause not found).
