class_name PlayerCamera
extends Camera2D

## Side-scroll camera. Owner doc: `docs/10_systems/CAMERA.md`.
##
## `top_level` is set in `_ready` on purpose. The camera is a *child* of the player so it travels
## with the scene, but it must not inherit the player's transform: §3's whole point is that the
## vertical anchor tracks the player's **last-grounded** Y rather than their live Y, which a
## rigid parent-child link makes impossible.

## CAMERA.md §1 — deadzone, 6 tiles wide by 3 tall.
const DEADZONE_TILES := Vector2(6.0, 3.0)

## CAMERA.md §2 — "Max lookahead distance 3 tiles", ease-in 0.5 s, ease-out 0.3 s.
## "Ease-out is faster than ease-in on purpose — a direction change should feel responsive."
const LOOKAHEAD_TILES := 3.0
const LOOKAHEAD_EASE_IN_S := 0.5
const LOOKAHEAD_EASE_OUT_S := 0.3

## CAMERA.md §3 — "On landing ... the anchor re-centers to the new grounded Y via a 0.25 s lerp,
## not an instant cut."
const LANDING_LERP_S := 0.25

var _target: Player = null
var _anchor := Vector2.ZERO
var _grounded_y := 0.0
var _lookahead := 0.0
var _landing_from_y := 0.0
var _landing_t := 1.0
var _bounds := Rect2()
var _has_bounds := false


func _ready() -> void:
	top_level = true
	_target = get_parent() as Player
	if _target == null:
		push_error("PlayerCamera: expected a Player parent")
		return
	_grounded_y = _target.global_position.y
	_anchor = _target.global_position
	global_position = _anchor


## CAMERA.md §4 — "The camera's viewport never shows beyond a map's authored bounds rect ...
## adjusted for half the viewport's extent." The rect is per-map authored data; `MapData`
## carries it as `size_tiles`, so the map scene injects it rather than this doc restating it.
func set_map_bounds(bounds_px: Rect2) -> void:
	_bounds = bounds_px
	_has_bounds = true


func _physics_process(delta: float) -> void:
	if _target == null:
		return
	_update_grounded_anchor(delta)
	_update_lookahead(delta)
	_apply_deadzone()
	global_position = _clamped_and_snapped()


## CAMERA.md §3 — grounded-follow, so an ordinary jump arc does not bob the camera every hop.
func _update_grounded_anchor(delta: float) -> void:
	var y := _target.global_position.y
	if _target.is_on_floor():
		if not is_equal_approx(_grounded_y, y):
			_landing_from_y = _anchor.y
			_landing_t = 0.0
			_grounded_y = y
	elif absf(y - _grounded_y) > DEADZONE_TILES.y * Traversal.TILE_PX:
		# "a long fall or a climb re-engages normal vertical tracking so the camera doesn't lose
		# the player."
		_grounded_y = y

	if _landing_t < 1.0:
		_landing_t = minf(1.0, _landing_t + delta / LANDING_LERP_S)
		_anchor.y = lerpf(_landing_from_y, _grounded_y, _landing_t)
	else:
		_anchor.y = _grounded_y


func _update_lookahead(delta: float) -> void:
	var direction := signf(_target.velocity.x)
	var goal := direction * LOOKAHEAD_TILES * Traversal.TILE_PX
	var ease_s := LOOKAHEAD_EASE_IN_S if not is_zero_approx(direction) else LOOKAHEAD_EASE_OUT_S
	var step := (LOOKAHEAD_TILES * Traversal.TILE_PX) * delta / ease_s
	_lookahead = move_toward(_lookahead, goal, step)


## CAMERA.md §1 — "the camera only starts tracking once the player crosses the deadzone's edge."
func _apply_deadzone() -> void:
	var half_x := DEADZONE_TILES.x * Traversal.TILE_PX * 0.5
	var dx := _target.global_position.x - _anchor.x
	if absf(dx) > half_x:
		_anchor.x += dx - signf(dx) * half_x


func _clamped_and_snapped() -> Vector2:
	var wanted := Vector2(_anchor.x + _lookahead, _anchor.y)
	if _has_bounds:
		var half := get_viewport_rect().size * 0.5 / zoom
		# If the map is narrower than the viewport, centering beats clamping to a negative range.
		if _bounds.size.x > half.x * 2.0:
			wanted.x = clampf(wanted.x, _bounds.position.x + half.x, _bounds.end.x - half.x)
		else:
			wanted.x = _bounds.get_center().x
		if _bounds.size.y > half.y * 2.0:
			wanted.y = clampf(wanted.y, _bounds.position.y + half.y, _bounds.end.y - half.y)
		else:
			wanted.y = _bounds.get_center().y
	# CAMERA.md §5 — "The camera's final render position is rounded to whole pixels every frame
	# — no sub-pixel camera position — to keep pixel art crisp."
	return wanted.round()
