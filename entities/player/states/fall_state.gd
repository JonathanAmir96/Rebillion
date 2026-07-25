extends PlayerState

## Descending, or airborne without having jumped. GLOSSARY token `fall`.
##
## MAP_TRAVERSAL.md §2: "**Falling from any height never damages the player**, regardless of
## distance — there is no fall-damage mechanic anywhere in this design." So this state has no
## impact handling, deliberately, and that is the doc's rule rather than an omission.


func state_name() -> StringName:
	return FALL


func parent_state() -> StringName:
	return AIRBORNE


func physics_update(delta: float) -> StringName:
	var climb := try_climb_mount()
	if climb != &"":
		return climb

	apply_gravity(delta)
	player().apply_air_control()

	if player().is_on_floor():
		return IDLE if is_zero_approx(horizontal_input()) else WALK
	return &""
