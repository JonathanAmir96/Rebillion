extends PlayerState

## Grounded, no horizontal input. GLOSSARY token `idle`.


func state_name() -> StringName:
	return IDLE


func parent_state() -> StringName:
	return GROUNDED


func enter(_from: StringName) -> void:
	player().velocity.x = 0.0


func physics_update(_delta: float) -> StringName:
	var climb := try_climb_mount()
	if climb != &"":
		return climb

	if not player().is_on_floor():
		return FALL
	if Input.is_action_just_pressed(&"jump"):
		return player().begin_jump()
	if not is_zero_approx(horizontal_input()):
		return WALK
	return &""
