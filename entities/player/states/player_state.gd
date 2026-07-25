class_name PlayerState
extends EntityState

## Shared base for the player's states.
##
## The state tokens and the two hierarchy tokens live here so no leaf state hardcodes a peer's
## name. `IDLE`/`WALK`/`JUMP`/`FALL`/`CLIMB` are GLOSSARY animation-state tokens
## (`docs/00_vision/GLOSSARY.md`, enforced by `tools/validate.py`). `GROUNDED`/`AIRBORNE` are
## **not** animation states and never reach content or an `AnimationPlayer` — they are internal
## hierarchy tokens, which is what `StateMachine.is_in` walks.

const IDLE := &"idle"
const WALK := &"walk"
const JUMP := &"jump"
const FALL := &"fall"
const CLIMB := &"climb"

## Internal hierarchy only. Not tokens; nothing outside the state machine may see these.
const GROUNDED := &"grounded"
const AIRBORNE := &"airborne"


func player() -> Player:
	return entity as Player


## -1.0, 0.0 or 1.0 from the horizontal move actions (`docs/10_systems/CONTROLS.md` §1).
func horizontal_input() -> float:
	return Input.get_axis(&"move_left", &"move_right")


## MAP_TRAVERSAL.md §1 — gravity, integrated before the move (semi-implicit Euler). The tick
## rate this assumes is pinned in `project.godot` under `[physics]`; `Traversal` derives the
## launch velocity from the same number.
func apply_gravity(delta: float) -> void:
	player().velocity.y += Traversal.gravity_px_s2() * delta


## MAP_TRAVERSAL.md §4 mount rule: "Player's `player_body` overlaps a `climbable` shape **and**
## the climb input is held".
##
## Implemented as *pressed*, not held, deliberately. Held, the mount condition and §4's
## auto-dismount condition are simultaneously true at either end of a rope, so the machine
## oscillates between `climb` and `fall` at the physics tick rate for as long as the key is down
## — the animation flickers, `is_on_floor()` thrashes, and CAMERA.md's grounded-Y anchor re-lerps
## every frame. Edge-triggering also stops a held `move_down` (which is CONTROLS.md §1's
## drop-through modifier) from snatching the player onto a rope that passes through a one-way
## platform. Both are filed for a ruling; this is the assumption M1 ships under.
func try_climb_mount() -> StringName:
	if not player().climbable_sensor.is_overlapping():
		return &""
	if Input.is_action_just_pressed(&"move_up") or Input.is_action_just_pressed(&"move_down"):
		return CLIMB
	return &""
