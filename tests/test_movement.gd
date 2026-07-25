extends SceneTree

## The platforming movement contract, asserted against the real authored map.
##
## Run: `godot --headless --fixed-fps 60 --script tests/test_movement.gd`
##
## `--fixed-fps` is what makes this deterministic: it "disables real-time synchronization", so
## physics advances by an exact fixed delta as fast as the CPU allows rather than being gated by
## wall clock. 60 ticks is exactly 1.000000 s of simulated time regardless of load.
##
## Three deliberate choices, each guarding a way this suite could pass while being useless:
##
## 1. **Expectations come from `tests/traversal_vectors.json`, never from `Traversal`.** A test
##    that read `Traversal.RUN_SPEED_TILES` could not fail when that constant changed. The JSON
##    is hand-transcribed from MAP_TRAVERSAL, so the doc is what the code is measured against.
## 2. **The geometry is the real `maps/geometry/map_013.tscn`, and the rope is built by the real
##    `GameMap.make_climbable`** from the real `data/maps/map_013.tres`. Neither side of the
##    comparison computed the other: the gap comes from authored content, the trajectory from the
##    engine.
## 3. **Negative controls.** Without them `gravity = 0` satisfies every positive assertion here.
##
## `ENGINEERING_STANDARDS.md` §7 asks for a test per load-bearing number rather than per
## function; the negative controls are the addition that makes each one discriminating.

const GEOMETRY_SCENE := preload("res://maps/geometry/map_013.tscn")
const PLAYER_SCENE := preload("res://entities/player/player.tscn")
const VECTORS_PATH := "res://tests/traversal_vectors.json"
const MAP_DATA_PATH := "res://data/maps/map_013.tres"

## Simulated-tick budget. A Godot test script that stops without calling `quit()` spins until the
## CI job timeout and reports "job timed out" rather than a failure -- which is exactly how
## `tests/test_rng.gd` fails on a bad vectors file today. This is independent of any scenario.
const TICK_BUDGET := 4000

var _v: Dictionary = {}
var _checks := 0
var _failures := 0
var _ticks := 0
var _tile := 16.0
var _player: Player = null


func _initialize() -> void:
	_run()


func _physics_process(_delta: float) -> bool:
	_ticks += 1
	if _ticks > TICK_BUDGET:
		printerr("test_movement: WATCHDOG -- %d simulated ticks without finishing" % TICK_BUDGET)
		quit(1)
		return true
	return false


func _run() -> void:
	# Untyped on purpose: assigning a failed `JSON.parse_string` (null) to a typed Dictionary is
	# a runtime error that aborts before the guard below can run -- the bug this file's sibling
	# `test_rng.gd:22-26` still has.
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(VECTORS_PATH))
	if parsed == null:
		printerr("test_movement: cannot read %s" % VECTORS_PATH)
		quit(2)
		return
	_v = parsed
	_tile = float(_v["tile_px"])

	_build_world()
	await _run_speed_is_8_tiles_per_second()
	await _clears_the_authored_5_tile_gap()
	await _reaches_the_authored_3_5_tile_apex()
	await _climbs_the_authored_rope()

	print("test_movement: %d checks, %d failure(s)" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


func _build_world() -> void:
	var world := Node2D.new()
	root.add_child(world)
	world.add_child(GEOMETRY_SCENE.instantiate())

	# The rope, built by production code from authored content.
	var map_data: MapData = ResourceLoader.load(MAP_DATA_PATH) as MapData
	if map_data == null:
		printerr("test_movement: cannot load %s" % MAP_DATA_PATH)
		quit(2)
		return
	for row: Dictionary in map_data.interactables:
		if String(row.get("type", "")) == "climbable":
			world.add_child(GameMap.make_climbable(row))

	_player = PLAYER_SCENE.instantiate()
	world.add_child(_player)


# --- the four load-bearing numbers -------------------------------------------------------------

## MAP_TRAVERSAL.md §1 -- `run_speed` 8 tiles/s.
func _run_speed_is_8_tiles_per_second() -> void:
	await _place(Vector2(60.0, float(_v["landing_shelf_top_px"])))
	Input.action_press(&"move_right")
	await _advance(8)  # let the state machine settle into `walk`
	var start := _player.global_position.x
	await _advance(int(_v["physics_hz"]))  # exactly one simulated second
	var travelled := (_player.global_position.x - start) / _tile
	Input.action_release(&"move_right")

	var expected := float(_v["run_speed_tiles_s"])
	_expect(absf(travelled - expected) <= 0.05,
		"run speed is %.4f tiles/s, contract %.1f" % [travelled, expected])
	_expect(_state() == &"walk",
		"grounded locomotion is the `walk` token, got `%s`" % _state())


## MAP_TRAVERSAL.md §1 -- `jump_distance` 5 tiles, authored at the §1.1 cap in map_013's geometry.
##
## Asserts a landing, not a distance: "did the player end up on the far shelf" is the thing that
## actually matters to a map author, and it cannot be satisfied by a trajectory that merely
## travels far while falling into the gap.
func _clears_the_authored_5_tile_gap() -> void:
	var lip := float(_v["spawn_shelf_right_edge_px"])
	var far_edge := float(_v["landing_shelf_left_edge_px"])
	await _place(Vector2(lip - 120.0, float(_v["landing_shelf_top_px"])))

	Input.action_press(&"move_right")
	await _advance(8)
	# Jump at the lip. Running into the gap first would test a fall, not a jump.
	var launched := false
	for i in 240:
		if not launched and _player.global_position.x >= lip - 4.0:
			Input.action_press(&"jump")
			await _advance(1)
			Input.action_release(&"jump")
			launched = true
			continue
		if launched and _player.is_on_floor() and _player.global_position.x > far_edge:
			break
		await _advance(1)
	Input.action_release(&"move_right")
	await _advance(4)

	_expect(_player.is_on_floor(), "landed on solid ground after the 5-tile gap")
	_expect(_player.global_position.x > far_edge,
		"cleared the authored 5-tile gap (x=%.1f, far edge %.1f)"
			% [_player.global_position.x, far_edge])

	# Negative control: the same jump must NOT clear a gap past the cap.
	var reach := (_player.global_position.x - (lip - 4.0)) / _tile
	_expect(reach < float(_v["unreachable_gap_tiles"]),
		"does not reach %.1f tiles (measured %.2f) -- gravity is real"
			% [float(_v["unreachable_gap_tiles"]), reach])


## MAP_TRAVERSAL.md §1 -- `jump_apex_height` 3.5 tiles, "max vertical rise reachable from a
## standing jump".
##
## One-sided by design. The contract is a *reachable* height: overshooting slightly is harmless,
## undershooting makes every ledge authored at the §1.1 cap unreachable. A symmetric
## `abs(h - 3.5) < tol` would model the design wrong. The upper bound is a drift guard, not part
## of the contract.
func _reaches_the_authored_3_5_tile_apex() -> void:
	# x=380 is clear of HighLedge (which starts at 496), so this measures a free vertical rise
	# rather than a head-bump.
	await _place(Vector2(380.0, float(_v["landing_shelf_top_px"])))
	var start_y := _player.global_position.y
	var apex_y := start_y

	Input.action_press(&"jump")
	await _advance(1)
	Input.action_release(&"jump")
	for i in 120:
		apex_y = minf(apex_y, _player.global_position.y)
		await _advance(1)
		if _player.is_on_floor() and i > 4:
			break

	var apex := (start_y - apex_y) / _tile
	var contract := float(_v["jump_apex_tiles"])
	_expect(apex >= contract,
		"apex reaches the authored %.1f-tile cap (measured %.4f)" % [contract, apex])
	_expect(apex <= contract + 0.25,
		"apex has not drifted above %.2f (measured %.4f)" % [contract + 0.25, apex])

	# Negative control: a rise past the cap must be out of reach.
	_expect(apex < float(_v["unreachable_rise_tiles"]),
		"cannot reach %.1f tiles (measured %.4f)" % [float(_v["unreachable_rise_tiles"]), apex])

	# And an authored ledge is landable. It sits at 2 tiles, not at the 3.5-tile cap: a ledge at
	# the cap cannot be landed on from the side at all, because at the moment the player crosses
	# its lip they have not reached apex and their head is inside the ledge. See the note in
	# maps/geometry/map_013.tscn -- that is §1.1's "not additive corners" warning, measured.
	await _place(Vector2(430.0, float(_v["landing_shelf_top_px"])))
	Input.action_press(&"move_right")
	await _advance(8)
	Input.action_press(&"jump")
	await _advance(1)
	Input.action_release(&"jump")
	for i in 120:
		await _advance(1)
		if _player.is_on_floor() and i > 4:
			break
	Input.action_release(&"move_right")
	await _advance(4)
	_expect(absf(_player.global_position.y - float(_v["high_ledge_top_px"])) < 1.0,
		"landed on the ledge authored at %.1f tiles (y=%.1f, ledge %.1f)"
			% [float(_v["high_ledge_rise_tiles"]), _player.global_position.y,
				float(_v["high_ledge_top_px"])])


## MAP_TRAVERSAL.md §4 -- the ONE first-class climb state: entered, moving at `climb_speed`,
## and exited by auto-dismount at the shape's vertical extent.
func _climbs_the_authored_rope() -> void:
	# The authored rope spans tiles y=12..45 at x=30; stand at its lower end.
	await _place(Vector2(488.0, 752.0))
	_expect(_player.climbable_sensor.is_overlapping(),
		"the authored `rope_furnace_shaft` is where the content says it is")

	# §4 mount. Edge-triggered, so this is a press rather than a hold -- see PlayerState.
	Input.action_press(&"move_up")
	await _advance(2)
	_expect(_state() == &"climb", "mounted the rope into `climb`, got `%s`" % _state())
	_expect(is_zero_approx(_player.velocity.x), "§4 zeroes horizontal velocity on mount")

	var start_y := _player.global_position.y
	await _advance(int(_v["physics_hz"]))
	var climbed := (start_y - _player.global_position.y) / _tile
	_expect(absf(climbed - float(_v["climb_speed_tiles_s"])) <= 0.05,
		"climb speed is %.4f tiles/s, contract %.1f"
			% [climbed, float(_v["climb_speed_tiles_s"])])
	_expect(_state() == &"climb", "still climbing mid-rope")

	# §4 auto-dismount at the top extent. Held all the way up, which is the case that used to
	# livelock: mount and auto-dismount were both true there on alternating ticks.
	var exited := false
	for i in 900:
		await _advance(1)
		if _state() != &"climb":
			exited = true
			break
	Input.action_release(&"move_up")
	_expect(exited, "auto-dismounted at the rope's top extent, ending in `%s`" % _state())
	_expect(_state() != &"climb", "climb state exited, not stuck")


# --- harness -----------------------------------------------------------------------------------

func _state() -> StringName:
	return _player.state_machine.current


func _place(where: Vector2) -> void:
	for action in [&"move_left", &"move_right", &"move_up", &"move_down", &"jump"]:
		Input.action_release(action)
	_player.global_position = where
	_player.velocity = Vector2.ZERO
	await _advance(6)  # settle onto the surface before measuring anything


func _advance(ticks: int) -> void:
	for i in ticks:
		await physics_frame


func _expect(condition: bool, label: String) -> void:
	_checks += 1
	if condition:
		print("  ok   %s" % label)
	else:
		_failures += 1
		printerr("  FAIL %s" % label)
