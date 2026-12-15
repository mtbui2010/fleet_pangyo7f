# Fleet pangyo7f: variables only. The rules (run, status, logs, stop, terminate, list, add, edit, delete) are in robot_fleet.
# make run SIM=procs|world  (simulators + manager)   make run CONFIRM_REAL=1  (the REAL fleet)   make help
FLEET_NAME := pangyo7f
ROBOT_FLEET_DIR ?= /media/cwroh-b/ws/workdir/robot_fleet_wt_make-fleet
include $(ROBOT_FLEET_DIR)/mk/fleet.mk
