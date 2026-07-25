extends PlayerState

## Rising after a jump. GLOSSARY token `jump`.
##
## Entered only through `Player.begin_jump()`, which owns the launch velocity so the drop-through
## chord (CONTROLS.md §1: `Down`/`S` held + `Space`) cannot accidentally launch instead of drop.


func state_name() -> StringName:
	return JUMP


func parent_state() -> StringName:
	return AIRBORNE


func physics_update(delta: float) -> StringName:
	var climb := try_climb_mount()
	if climb != &"":
		return climb

	apply_gravity(delta)
	player().apply_air_control()

	# Apex reached: velocity has turned over. `fall` owns the descent so the animation and the
	# camera's grounded-Y re-engagement key off one state, not off a sign test in two places.
	if player().velocity.y >= 0.0:
		return FALL
	if player().is_on_ceiling():
		player().velocity.y = 0.0
		return FALL
	return &""
