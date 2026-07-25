extends PlayerState

## Ropes and ladders. GLOSSARY token `climb`.
##
## `docs/15_maps_system/MAP_TRAVERSAL.md` §4: "**Climbing is a single, first-class state
## implemented once** — ropes and ladders are the *same* mechanic with a different visual
## dressing; there is no separate rope-swing physics or ladder-specific code path." This is that
## one state. Nothing here reads `visual`, and nothing per-map may reimplement it.
##
## §4's table in full: horizontal run velocity zeroes and gravity suspends on mount;
## `climb_speed` is 4 tiles/s vertical-only; auto-dismount at either end of the shape's vertical
## extent; manual dismount is a jump into a fixed 1.5-tile horizontal hop; attacks are disabled
## (M2 — there is no attack to disable yet, so nothing is written for it here).


func state_name() -> StringName:
	return CLIMB


func enter(_from: StringName) -> void:
	# §4 mount: "horizontal run velocity zeroes, gravity suspends".
	player().velocity = Vector2.ZERO
	# A drop-through window left open across a mount would restore collision mid-climb; the
	# component is a mask timer, not a state, so exiting to `climb` must cancel it explicitly.
	player().dropthrough.cancel()


func physics_update(_delta: float) -> StringName:
	# §4 manual dismount: "Jump input while climbing performs a fixed 1.5-tile horizontal hop off
	# in the facing direction, then resumes normal jump/fall physics." Checked before the extent
	# test so a jump on the exact frame the extent is reached resolves as the player's explicit
	# input rather than the automatic exit — the doc lists the three dismount rules with no
	# ordering, which is filed for a ruling.
	if Input.is_action_just_pressed(&"jump"):
		player().velocity.x = player().facing * Traversal.DISMOUNT_HOP_TILES * Traversal.TILE_PX
		return player().begin_jump()

	# §4 side dismount: "Moving horizontally off the climbable shape onto adjacent solid ground
	# steps off normally." Losing the shape entirely also exits — a climbable can be left
	# sideways, and §4 lists no rule for that (filed).
	if not player().climbable_sensor.is_overlapping():
		return FALL

	var vertical := Input.get_axis(&"move_up", &"move_down")
	# §4 — `climb_speed` 4 tiles/s, vertical-only.
	player().velocity = Vector2(0.0, vertical * Traversal.climb_speed_px_s())

	var extent: Dictionary = player().climbable_sensor.extent()
	if not extent.is_empty():
		# §4 auto-dismount: "Reaching either end of the climbable shape's vertical extent returns
		# to `idle`/`fall`." The pivot is feet-center (§1 preamble), so the comparison is against
		# the pivot directly and needs no half-height correction.
		var feet := player().global_position.y
		if vertical < 0.0 and feet <= float(extent["top"]):
			player().global_position.y = float(extent["top"])
			return FALL
		if vertical > 0.0 and feet >= float(extent["bottom"]):
			player().global_position.y = float(extent["bottom"])
			return FALL

	return &""
