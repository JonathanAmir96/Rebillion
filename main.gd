extends Node

## M0 boot scene. The milestone is "the project exists, the content pipeline works, and
## `Database` can hand any content file to code that does not exist yet"
## (`docs/30_engineering/CODING_PASS_BRIEF.md` §5, M0 row), so this reports what loaded and stops.
##
## M1 makes it enter the hand-picked Emberfoot map (§5, M1 row). Nothing here is a system: the
## map's own systems are nodes inside the map scene, so they reset on transition.

## §5's M1 row calls for "a hand-picked Emberfoot map". `map_013` — "Old Kiln Tunnels, the Furnace
## Depths" — is the pick, on evidence: 19 `climbable` interactables exist across all 333 maps and
## only two sit in Emberfoot, of which map_012's is `visual: ladder` and this one's is
## `visual: rope`. The DoD says "climbs a **rope**". Its `rope_furnace_shaft` also spans 34 tiles,
## so mount, climb and auto-dismount at *both* ends are all exercised by one placement.
const FIRST_MAP: StringName = &"map_013"


func _ready() -> void:
	print("Rebillion M0 — Database loaded %d content resources." % Database.loaded_count)
	print("Rng run_seed = 0x%08X across %d ES-007 streams." % [Rng.run_seed, Rng.STREAMS.size()])
	# Deferred: during `_ready` the tree root is still setting up children, so `add_child` on it
	# is refused. One frame later the transition is an ordinary one.
	_enter_first_map.call_deferred()


func _enter_first_map() -> void:
	if not SceneManager.change_map(FIRST_MAP, &"main"):
		# ES-008 "Missing scene ... at boot (no current scene) fall back to the title screen".
		# The boot call site is where that fallback belongs: `change_map` cannot detect "this was
		# the first map" from inside, because `main.tscn` is already the current scene.
		push_error("main: could not enter '%s' — falling back to the title screen" % FIRST_MAP)
		get_tree().change_scene_to_file(SceneManager.TITLE_SCENE)
