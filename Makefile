# Fleet pangyo7f: variables only. The rules (run, status, logs, stop, terminate, list, add, edit, delete) are in robot_fleet.
# make run SIM=procs|mujoco|isaac  (simulators + manager)   make run CONFIRM_REAL=1  (the REAL fleet)   make help
FLEET_NAME := pangyo7f
# the robot_fleet repo next to this one (set ROBOT_FLEET_DIR to use another place)
ifndef ROBOT_FLEET_DIR
ROBOT_FLEET_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))../robot_fleet)
endif
# SIM=isaac is the SIM=mujoco fleet on the Isaac world; set before the include, which reads SIM.
# "issac" works too: the robot declarations name the backend so
ifneq ($(filter isaac issac,$(SIM)),)
override SIM := world
# the run card and its stop hint say isaac
SIM_SHOWN := isaac
ISAAC := 1
endif
include $(ROBOT_FLEET_DIR)/mk/fleet.mk

# the world of this fleet (site/world.yaml is not in robot_body's format); egl, or a world on the host cannot draw
# the cameras; then wait until its robot services answer
FLEET_WORLD := $(CURDIR)/worlds/five_robots_7f/world.yaml
SIM_WORLD = MUJOCO_GL=egl $(MAKE) -C $(ROBOT_BODY_DIR) run-world SIM= WORLD=$(FLEET_WORLD) && for i in $$(seq 90); do $(BRAINS) world-up --fleet-dir . && break; sleep 1; done

# one world at a time: both use the same ports. The host world is MuJoCo, the box world is Isaac.
MUJOCO_WORLD_STOP = $(MAKE) -C $(ROBOT_BODY_DIR) IN=host SIM= WORLD=$(FLEET_WORLD) stop-world

ifdef ISAAC
# Isaac needs a free GPU and the box sim_jazzy; pass OMNI_KIT_ACCEPT_EULA=YES. run-world stops the world it started before.
ISAAC_WORLD = $(MAKE) -C $(ROBOT_BODY_DIR) IN=box SIM= WORLD=$(CURDIR)/worlds/five_robots_7f/world_isaac.yaml
# never fall back to the MuJoCo world when Isaac does not answer
SIM_WORLD = { echo "the Isaac world does not answer: see the run-world output"; exit 1; }
# `make run` calls make again under its verdict tool: only that inner run starts the world
ifndef RUN_VERDICT_WRAP
run: isaac-world
endif
stop: isaac-world-stop
.PHONY: isaac-world isaac-world-stop
isaac-world:
	$(MUJOCO_WORLD_STOP)
	$(ISAAC_WORLD) run-world
	for i in $$(seq 300); do $(BRAINS) world-up --fleet-dir . && break; sleep 1; done
isaac-world-stop:
	$(ISAAC_WORLD) stop-world
else ifneq ($(filter world mujoco,$(SIM)),)
ISAAC_WORLD_STOP = $(MAKE) -C $(ROBOT_BODY_DIR) IN=box SIM= WORLD=$(CURDIR)/worlds/five_robots_7f/world_isaac.yaml stop-world
ifndef RUN_VERDICT_WRAP
run: isaac-world-clear
endif
stop: mujoco-world-stop
.PHONY: isaac-world-clear mujoco-world-stop
# "-": a machine without the box has no Isaac world to stop
isaac-world-clear:
	-$(ISAAC_WORLD_STOP)
mujoco-world-stop:
	$(MUJOCO_WORLD_STOP)
endif

# must stay the last include: robot_fleet help prints the first comment block of the last file read
include $(CURDIR)/help.mk
