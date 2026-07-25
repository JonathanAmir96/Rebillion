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

var _pending_spawn: StringName = &""


## Where the arriving map scene should place the player. Cleared on read, so a later map that
## never asks cannot inherit a stale spawn.
func take_pending_spawn() -> StringName:
	var spawn := _pending_spawn
	_pending_spawn = &""
	return spawn


## Transition to `map_id`, arriving at `spawn_id`. Returns `true` when the change was accepted.
##
## ES-008 "Missing scene / failed `change_scene`": dev `push_error`; prod **refuses** — abort the
## transition and stay on the current scene, or fall back to the title screen when there is no
## current scene (boot). Never a half-torn-down tree.
func change_map(map_id: StringName, spawn_id: StringName = &"") -> bool:
	var data := Database.get_map(map_id)
	var scene_path := "res://maps/%s.tscn" % data.id
	if not ResourceLoader.exists(scene_path):
		push_error("SceneManager: no scene at %s for map '%s' — transition refused (ES-008)" % [scene_path, map_id])
		if get_tree().current_scene == null:
			get_tree().change_scene_to_file(TITLE_SCENE)
		return false
	_pending_spawn = spawn_id
	var error := get_tree().change_scene_to_file(scene_path)
	if error != OK:
		_pending_spawn = &""
		push_error("SceneManager: change_scene_to_file(%s) failed (%d) — staying put (ES-008)" % [scene_path, error])
		return false
	return true
