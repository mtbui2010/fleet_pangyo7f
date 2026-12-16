# Fleet pangyo7f: variables only. The rules (run, status, logs, stop, terminate, list, add, edit, delete) are in robot_fleet.
# make run SIM=procs|world  (simulators + manager)   make run CONFIRM_REAL=1  (the REAL fleet)   make help
FLEET_NAME := pangyo7f
ROBOT_FLEET_DIR ?= /media/cwroh-b/ws/workdir/robot_fleet
include $(ROBOT_FLEET_DIR)/mk/fleet.mk

# the world of this fleet (site/world.yaml is not in robot_body's format); egl, or a world on the host cannot draw
# the cameras; then wait until its robot services answer
FLEET_WORLD := $(ROBOT_BODY_DIR)/worlds/five_robots_7f/world.yaml
SIM_WORLD = MUJOCO_GL=egl $(MAKE) -C $(ROBOT_BODY_DIR) run-world WORLD=$(FLEET_WORLD) && for i in $$(seq 90); do $(BRAINS) world-up --fleet-dir . && break; sleep 1; done
