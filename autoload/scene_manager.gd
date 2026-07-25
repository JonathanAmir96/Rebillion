extends Node

## Map transitions: unload -> load -> spawn placement. Owned by
## `docs/30_engineering/CODING_PASS_BRIEF.md` §4.4.
##
## The **only** thing that calls `get_tree().change_scene*`, and it keeps **no per-map state** —
## map-scoped systems (spawn, loot) are nodes inside the map scene so they reset on transition
## (`docs/30_engineering/ENGINEERING_STANDARDS.md`).
##
## The pending spawn id is transition-scoped, not per-map state: the arriving scene consumes it
## in the same frame it is set, and it is cleared on read.

const TITLE_SCENE: String = "res://ui/title.tscn"

## The one map scene, for every map (`maps/map.gd`).
##
## M0 resolved `res://maps/<map_id>.tscn` per map. That convention never executed -- `maps/` did
## not exist, so every call took the refuse path -- and it was redundant besides: all 333 authored
## maps already carry `spawn_points[].tile`, `portals[].at`, `spawn_zones[].rect_tiles`,
## `interactables[].at_tile` and `moving_platforms[].path` as data. Authoring a scene per map
## would have put every portal position in both the `.tres` and the `.tscn`, where nothing in the
## toolchain could see them diverge. Prime directive 1 is data-driven-always, so the map is built
## from `MapData` and only its walkable geometry -- the one thing `00_vision/SCOPE.md` defers to
## the engine pass -- is authored per map, as `maps/geometry/<map_id>.tscn`.
const MAP_SCENE: PackedScene = preload("res://maps/map.tscn")

## The arriving spawn is **injected** into the map scene rather than parked here for it to
## collect. M0's `_pending_spawn` + `take_pending_spawn()` pair returned the same `&""` for
## "none requested", "already consumed" and "legitimately empty", so a second caller in the
## arriving scene silently placed the player at the origin. Injection removes the shared slot,
## and with it the ordering question -- there is nothing to collect and nothing to clear.


## Transition to `map_id`, arriving at `spawn_id`. Returns `true` when the change was accepted.
##
## ES-008 "Missing scene / failed `change_scene`": dev `push_error`; prod **refuses** — abort the
## transition and stay on the current scene, or fall back to the title screen when there is no
## current scene (boot). Never a half-torn-down tree.
func change_map(map_id: StringName, spawn_id: StringName = &"") -> bool:
	var data := Database.get_map(map_id)
	var arriving: GameMap = MAP_SCENE.instantiate() as GameMap
	if arriving == null:
		push_error("SceneManager: %s did not instantiate as a GameMap — refused (ES-008)" % MAP_SCENE.resource_path)
		return false

	# Injected before the scene enters the tree, because `GameMap._ready` builds the map from it.
	arriving.setup(data, spawn_id)

	var tree := get_tree()
	var outgoing := tree.current_scene
	tree.root.add_child(arriving)
	tree.current_scene = arriving
	if outgoing != null:
		# Freed deferred, so the outgoing scene is never torn down mid-frame while something
		# still holds it -- ES-008's "Never a half-torn-down tree".
		outgoing.queue_free()

	EventBus.map_changed.emit(StringName(data.id), spawn_id)
	return true
