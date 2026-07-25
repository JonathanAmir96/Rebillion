class_name Player
extends CharacterBody2D

## The player entity.
##
## `docs/30_engineering/ENGINEERING_STANDARDS.md` "Entity pattern": "Player and Monster share
## components but are separate scenes." Behavior lives in the components and states this node
## wires together, not here — this script owns only what genuinely belongs to the body: the
## launch velocity, air control, facing, and the one `move_and_slide` call.
##
## Pivot is **feet-center** (`docs/15_maps_system/MAP_TRAVERSAL.md` §1 preamble,
## ENGINEERING_STANDARDS "Pixel rendering"), so `global_position` *is* the point every vertical
## distance in MAP_TRAVERSAL is measured from. The collision shape is offset upward to put the
## body above the origin rather than centered on it.
##
## No `Hurtbox`/`Hitbox`: those are M2 and adding them now would be a hit-frame with nothing to
## hit (`docs/30_engineering/CODING_PASS_BRIEF.md` §5).

@onready var state_machine: StateMachine = %StateMachine
@onready var climbable_sensor: ClimbableSensor = %ClimbableSensor
@onready var dropthrough: OneWayDropthrough = %OneWayDropthrough
@onready var rig: Node2D = %Rig

## +1 facing right, -1 facing left. `docs/10_systems/CONTROLS.md` §1 makes mouse side authoritative
## when a mouse is present; M1 has no aiming, so this follows the last move direction, which is
## §1's stated fallback.
var facing := 1.0


func _ready() -> void:
	collision_layer = Layers.Mask.PLAYER_BODY
	# The player collides with solid ground, one-way platforms, and nothing else in M1.
	# `climbable` is sensed by an Area2D, never collided with — a rope is not a wall.
	collision_mask = Layers.Mask.WORLD | Layers.Mask.ONE_WAY
	# MAP_TRAVERSAL.md §1 — footholds are "line segments of arbitrary angle". The grade above
	# which one stops being walkable is a dangling Open Question (filed), so this keeps Godot's
	# default rather than inventing a cap; `map_013` is a built structure and stays on-grid.
	floor_stop_on_slope = true
	dropthrough.setup(self)
	state_machine.setup(self)


func _physics_process(delta: float) -> void:
	state_machine.physics_update(delta)
	dropthrough.physics_update(delta)
	move_and_slide()


## Enter the jump, or drop through the platform underfoot.
##
## `docs/10_systems/CONTROLS.md` §1 binds drop-through as "`Down`/`S` held + `Space`" and notes
## that context disambiguates it from a plain jump: "standing on a one-way platform + `Space`".
## Both readings of `Space` resolve here, in one place, so no state has to know the chord.
func begin_jump() -> StringName:
	if is_on_floor() and Input.is_action_pressed(&"move_down") and _standing_on_one_way():
		dropthrough.request()
		return PlayerState.FALL
	# MAP_TRAVERSAL.md §1 — the launch velocity that actually reaches the 3.5-tile apex at this
	# tick rate. `Traversal` owns the derivation; see its class doc for why it is not the doc's
	# printed 358.
	velocity.y = -Traversal.jump_velocity_px_s(float(Engine.physics_ticks_per_second))
	return PlayerState.JUMP


## Horizontal control while airborne. MAP_TRAVERSAL.md §1 authors no reduced-air-control rule and
## derives `jump_distance` from "takeoff at `run_speed`", so control stays at full `run_speed` —
## anything less would make the authored 5-tile gap uncrossable.
func apply_air_control() -> void:
	var direction := Input.get_axis(&"move_left", &"move_right")
	velocity.x = direction * Traversal.run_speed_px_s()
	if not is_zero_approx(direction):
		set_facing(signf(direction))


## Facing is a horizontal flip of the whole sprite stack, never per-layer
## (`docs/40_assets/CHARACTER_COMPOSITING.md` §1).
func set_facing(direction: float) -> void:
	if is_zero_approx(direction) or direction == facing:
		return
	facing = direction
	rig.scale.x = absf(rig.scale.x) * facing


func _standing_on_one_way() -> bool:
	for i in get_slide_collision_count():
		var collider: Object = get_slide_collision(i).get_collider()
		if collider is CollisionObject2D \
				and (collider as CollisionObject2D).collision_layer & Layers.Mask.ONE_WAY != 0:
			return true
	return false
