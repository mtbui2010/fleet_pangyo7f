# fleet_pangyo7f

A fleet of robots for `robot_fleet`, made by `make fleet`. Robots: see `make list`.

- `fleet.yaml`: what the manager loads (robots, logical places, policy). `site/`: the site layer (`site.yaml`) and one file per robot.
- `make run SIM=procs` (a simulator process per robot) or `SIM=world` (one shared world), then the manager.
- `make run CONFIRM_REAL=1`: the REAL fleet. It needs `CONFIRM_REAL=1` and is refused when a real robot meets `approval: auto`.
- `make list | add | edit ID=x | delete ID=x`: change the robots; a running manager gets the same change (409 puts the files back).
- `make status | logs | stop | terminate PORT=8100`.

Docs: robot_fleet/docs/make_fleet.md. The fleet never moves a robot itself.
