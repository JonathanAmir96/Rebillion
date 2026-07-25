extends SceneTree

## The ES-008 error contract, asserted.
##
## Run: `godot --headless --script tests/test_database.gd`
##
## `docs/30_engineering/ENGINEERING_STANDARDS.md` ES-008 fixes one rule this file exists to pin:
## the prod column is "what the *same* call site does once asserts are compiled out — never a
## second, silently different code path, and never a bare `null` for a caller to branch on."
##
## That was false until the `Database._fail` fix. A failed `assert` in a debug build does not
## halt: it raises a SCRIPT ERROR and returns from the *enclosing* function with the return
## type's default. Written inline, the assert therefore skipped `_lookup`'s quarantine `return`
## and handed dev callers exactly the `null` the amendment outlaws, while prod got the
## placeholder — the two-path split ES-008 was written to prevent, inverted so that the safer
## build was the exported one.
##
## Every assertion below fails if that regresses. `autoload/scene_manager.gd` is the live
## consumer: it obeys the contract by not null-checking, so a `null` here is a crash there.

## Autoloads are not instantiated in a `--script` run, so the singleton is built here — the same
## way `tests/test_rng.gd` preloads `autoload/rng.gd` rather than reaching for `Rng`.
const DatabaseScript := preload("res://autoload/database.gd")

var _checks := 0
var _failures := 0
var Database: Node


func _initialize() -> void:
	_run()


func _run() -> void:
	Database = DatabaseScript.new()
	root.add_child(Database)
	await process_frame  # let `_ready()` load `data/` and build the placeholders

	_unknown_id_returns_a_placeholder_never_null()
	_placeholder_is_visibly_wrong()
	_known_id_still_resolves()
	_quarantine_does_not_shrink_the_loaded_set()
	print("test_database: %d checks, %d failure(s)" % [_checks, _failures])
	quit(1 if _failures > 0 else 0)


## ES-008 "Unknown content ID from `Database`" — quarantine, "never `null`".
func _unknown_id_returns_a_placeholder_never_null() -> void:
	# Every getter, because each one re-introduces the null risk through its own `as` cast.
	_expect_not_null(Database.get_map(&"map_does_not_exist"), "get_map")
	_expect_not_null(Database.get_monster(&"mob_does_not_exist"), "get_monster")
	_expect_not_null(Database.get_npc(&"npc_does_not_exist"), "get_npc")
	_expect_not_null(Database.get_quest(&"quest_does_not_exist"), "get_quest")
	_expect_not_null(Database.get_skill(&"skill_does_not_exist"), "get_skill")
	_expect_not_null(Database.get_item(&"item_does_not_exist"), "get_item")
	_expect_not_null(Database.get_job(&"job_does_not_exist"), "get_job")
	_expect_not_null(Database.get_drop_table(&"drop_does_not_exist"), "get_drop_table")


## "substitute something visibly wrong" — a placeholder that looked valid would be worse than
## a crash, because it would ship.
func _placeholder_is_visibly_wrong() -> void:
	var map: MapData = Database.get_map(&"map_does_not_exist")
	_expect(map.id == "MISSING", "placeholder id is 'MISSING', got '%s'" % map.id)


func _known_id_still_resolves() -> void:
	# map_013 is M1's hand-picked Emberfoot map; if quarantine ever swallowed a real id the
	# whole milestone would silently run against the placeholder.
	var map: MapData = Database.get_map(&"map_013")
	_expect(map.id == "map_013", "map_013 resolves to itself, got '%s'" % map.id)
	_expect(not map.spawn_points.is_empty(), "map_013 carries its authored spawn_points")


## A quarantined *lookup* must not mutate the loaded set. This is the regression guard for the
## erase-cascade: `_broken_reference` used to drop the whole `MapData` when one portal failed to
## resolve, and the next map pointing at the erased one failed in turn, unzipping the world graph
## in `DirAccess` order.
func _quarantine_does_not_shrink_the_loaded_set() -> void:
	var before: int = Database.loaded_count
	Database.get_map(&"another_missing_map")
	Database.get_monster(&"another_missing_mob")
	_expect(Database.loaded_count == before,
		"loaded_count unchanged by quarantine (%d -> %d)" % [before, Database.loaded_count])


func _expect_not_null(value: Variant, label: String) -> void:
	_expect(value != null, "%s(unknown) returns a placeholder, not null (ES-008)" % label)


func _expect(condition: bool, label: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		printerr("  FAIL: %s" % label)
