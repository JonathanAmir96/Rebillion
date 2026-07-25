extends PlayerState

## Grounded horizontal locomotion. GLOSSARY token `walk`.
##
## `docs/40_assets/ANIMATION_STATES.md` §5 defines `walk` as "Grounded horizontal locomotion:
## **player run input**" — so the *input* is run and the *state* is walk. There is no `run`
## token; the closed set has twelve and "no entity of any kind uses a 13th".


func state_name() -> StringName:
	return WALK


func parent_state() -> StringName:
	return GROUNDED


func physics_update(_delta: float) -> StringName:
	var climb := try_climb_mount()
	if climb != &"":
		return climb

	var direction := horizontal_input()
	# MAP_TRAVERSAL.md §1 — `run_speed` 8 tiles/s. No acceleration curve is authored, so this is
	# a direct set: the doc's figure is a speed, not a target to ease toward.
	player().velocity.x = direction * Traversal.run_speed_px_s()
	if not is_zero_approx(direction):
		player().set_facing(signf(direction))

	if not player().is_on_floor():
		return FALL
	if Input.is_action_just_pressed(&"jump"):
		return player().begin_jump()
	if is_zero_approx(direction):
		return IDLE
	return &""
