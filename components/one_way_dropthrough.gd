class_name OneWayDropthrough
extends Node

## Drop-through for one-way platforms, implemented once
## (`docs/30_engineering/ENGINEERING_STANDARDS.md`).
##
## `docs/15_maps_system/MAP_TRAVERSAL.md` §3: the drop-through input "suspends the player's
## `player_body` (layer 3) collision against layer 2 for a short window (**0.3 s**), then
## restores it once clear — long enough to fall clear of the platform, short enough that it
## cannot be held indefinitely as a stealth mode."
##
## Two traps that sentence leaves open, closed here rather than left to a call site:
##
## 1. **Re-arming.** The 0.3 s cap is stated as the reason a player cannot hold this open
##    indefinitely, but nothing says the window cannot be re-armed while already active. Mashing
##    the input at 4 Hz would make every one-way platform permanently passable — exactly the
##    stealth mode the cap exists to prevent. `request()` is a no-op while the window is open.
## 2. **Ownership.** The window is a collision-mask timer, not a state, so exiting the state
##    machine does not cancel it. A player who dies mid-window and respawns onto a one-way
##    platform would drop straight through their own respawn point. `cancel()` is called on
##    teardown, and the map scene resets with the player.
##
## The doc says both "for 0.3 s" and "once clear" without ruling which wins; the interaction with
## `water_physics` (half gravity, same fixed window) is filed as a GitHub issue. This
## implementation uses the stated 0.3 s and cites that issue.

var _body: CharacterBody2D = null
var _remaining := 0.0


func setup(body: CharacterBody2D) -> void:
	_body = body


## Begin the suspension window. No-op if one is already open (trap 1 above).
func request() -> bool:
	if _body == null or is_active():
		return false
	_remaining = Traversal.DROP_THROUGH_WINDOW_S
	_body.set_collision_mask_value(_one_way_layer_number(), false)
	return true


func is_active() -> bool:
	return _remaining > 0.0


## Restore collision immediately, whether or not the window has elapsed.
func cancel() -> void:
	if _body == null:
		return
	_remaining = 0.0
	_body.set_collision_mask_value(_one_way_layer_number(), true)


func physics_update(delta: float) -> void:
	if not is_active():
		return
	_remaining -= delta
	if _remaining <= 0.0:
		cancel()


func _exit_tree() -> void:
	cancel()


## Godot's `set_collision_mask_value` takes the 1-based inspector layer number, not the mask bit,
## so the enum is converted rather than a raw `2` being written here.
func _one_way_layer_number() -> int:
	return _layer_number_of(Layers.Mask.ONE_WAY)


func _layer_number_of(mask: int) -> int:
	var number := 0
	var probe := mask
	while probe > 0:
		probe >>= 1
		number += 1
	return number
