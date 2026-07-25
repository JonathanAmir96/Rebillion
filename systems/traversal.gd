class_name Traversal
extends RefCounted

## The platforming movement contract, as arithmetic.
##
## Owner doc: `docs/15_maps_system/MAP_TRAVERSAL.md`. This class restates no rule (CLAUDE.md
## Law 2) — it holds the three locked headline figures and *derives* everything else from them,
## so there is no second place a jump number can drift to.
##
## Pure and stateless on purpose. Nothing here touches a node, which is what lets
## `tests/test_movement.gd` assert the numbers without standing up a scene, and what keeps the
## derivation reviewable next to the doc it implements.
##
## ## Why `jump_velocity_px_s` is not the doc's printed 358
##
## `MAP_TRAVERSAL.md:31-36` prints a derived reference pair (`g ~= 1147`, `v0 ~= 358`) and
## `:38-40` rules that "final in-engine tuning may deviate slightly from the derived reference as
## long as it preserves the three headline figures above; those are the design contract, the
## derived pair is a starting point, not a separate lock."
##
## Two things make the printed pair miss. Rounding: the exact values are 1146.88 and 358.4, and
## the printed ones land the apex at 3.4918 tiles — under the 3.5 cap that `:57-59` explicitly
## authorizes authoring against. Discrete integration: a semi-implicit Euler step applies gravity
## before the move, which costs a further `g*dt/2` of launch velocity. Measured on 4.7.stable at
## 60 Hz with the doc's printed pair: apex 3.31 tiles, distance 4.93 tiles — both caps missed, so
## a ledge authored at the cap is unreachable.
##
## So the headline figures are held as constants and `v0` is solved from them, including the
## half-step correction. That makes the tick rate load-bearing: it is pinned in `project.godot`
## under `[physics]`, and the two must change together.

## MAP_TRAVERSAL.md §1 preamble — "tile grid **16 px**" (ART_BIBLE `base_unit_px`, AB-001).
const TILE_PX := 16.0

## MAP_TRAVERSAL.md §1 — `run_speed`, "**8 tiles/s** (128 px/s)". The design contract.
const RUN_SPEED_TILES := 8.0

## MAP_TRAVERSAL.md §1 — `jump_apex_height`, "**3.5 tiles**". The design contract.
const JUMP_APEX_TILES := 3.5

## MAP_TRAVERSAL.md §1 — `jump_distance`, "**5 tiles**" at `run_speed`. The design contract.
const JUMP_DISTANCE_TILES := 5.0

## MAP_TRAVERSAL.md §4 — `climb_speed`, "**4 tiles/s** (half `run_speed`) — vertical-only".
const CLIMB_SPEED_TILES := 4.0

## MAP_TRAVERSAL.md §4 — manual dismount is "a fixed **1.5-tile** horizontal hop off in the
## facing direction, then resumes normal jump/fall physics".
const DISMOUNT_HOP_TILES := 1.5

## MAP_TRAVERSAL.md §3 — drop-through suspends `player_body` against layer 2 for "**0.3 s**".
const DROP_THROUGH_WINDOW_S := 0.3


## `run_speed` in px/s.
static func run_speed_px_s() -> float:
	return RUN_SPEED_TILES * TILE_PX


## `climb_speed` in px/s (MAP_TRAVERSAL §4).
static func climb_speed_px_s() -> float:
	return CLIMB_SPEED_TILES * TILE_PX


## Total air time of a full running jump, in seconds.
##
## Derived, not authored: a jump that covers `jump_distance` while travelling at `run_speed`
## takes exactly `distance / speed`. MAP_TRAVERSAL's own reference table prints 0.625 s.
static func air_time_s() -> float:
	return (JUMP_DISTANCE_TILES * TILE_PX) / run_speed_px_s()


## Gravity in px/s^2. From `T = 2*v0/g` with `v0` below; the doc's reference prints ~1147.
static func gravity_px_s2() -> float:
	return 2.0 * _jump_velocity_continuous_px_s() / air_time_s()


## Launch velocity in px/s for a given physics tick rate.
##
## The `+ g*dt/2` term is the semi-implicit Euler half-step correction — see the class doc. Pass
## the *actual* tick rate; `Engine.physics_ticks_per_second` is the honest source at runtime.
static func jump_velocity_px_s(physics_ticks_per_second: float) -> float:
	return _jump_velocity_continuous_px_s() \
		+ gravity_px_s2() / (2.0 * physics_ticks_per_second)


## The continuous-time solution, kept private because using it directly is the bug this class
## exists to prevent. From `apex = v0*T/4`, so `v0 = 4*apex/T` — exactly 358.4 px/s.
static func _jump_velocity_continuous_px_s() -> float:
	return 4.0 * (JUMP_APEX_TILES * TILE_PX) / air_time_s()
