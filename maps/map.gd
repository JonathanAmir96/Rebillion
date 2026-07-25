class_name GameMap
extends Node2D

## The one map scene. Every map in the game is this scene plus its geometry sub-scene.
##
## `docs/30_engineering/ENGINEERING_STANDARDS.md` prime directive 1 is data-driven-always ("a new
## monster needs zero code"), and a map is already data: across all 333 authored maps,
## `spawn_points[].tile`, `portals[].at`, `spawn_zones[].rect_tiles`, `interactables[].at_tile`
## and `moving_platforms[].path` all carry coordinates. The single exception is walkable ground,
## which `docs/00_vision/SCOPE.md` defers to the engine pass: "Map YAMLs describe structure ... at
## design granularity, **not geometry**; exact foothold segments and terrain-chunk placement
## happen in the engine pass."
##
## So the split is: everything positional comes from `MapData` at runtime, and the *only*
## per-map authored artifact is `maps/geometry/<map_id>.tscn`, which holds footholds and terrain
## art and nothing else. Authoring a full scene per map instead would put every portal position
## in two places — the `.tres` and the `.tscn` — and nothing in the toolchain could see them
## diverge, because `validate.py`, `roundtrip_check.py` and the `data/` gate all stop at `data/`.
##
## Map-scoped systems are nodes inside this scene so they reset on transition
## (ENGINEERING_STANDARDS "Autoloads (sparingly)").

const GEOMETRY_PATH := "res://maps/geometry/%s.tscn"
const PLAYER_SCENE := preload("res://entities/player/player.tscn")

## MAP_LAYERS.md §2 defines exactly one playfield stack and offers no variation mechanism, and
## §2.1's collision enum is locked by ENGINEERING_STANDARDS — so a second preset would be an ES
## amendment, not content. All 333 maps author `standard`. The field is validated here rather
## than dispatched on: a selector with one possible value is dead flexibility, and the deletion
## of the field is filed as a schema issue.
const SUPPORTED_LAYERS_PRESET := "standard"

var data: MapData = null

## Which authored spawn point to arrive at. Injected rather than pulled from `SceneManager`:
## "signals up, calls down" (ENGINEERING_STANDARDS directive 4), and a map that reached up into
## an autoload could not be built by a test, which is how this was caught.
var arrive_at: StringName = &""

@onready var _geometry_root: Node2D = %Geometry
@onready var _entities: Node2D = %Entities
@onready var _interactables: Node2D = %Interactables

var _player: Player = null


## Inject the map's data and arrival spawn. Called by `SceneManager` before the scene is added.
func setup(map_data: MapData, spawn_id: StringName = &"") -> void:
	data = map_data
	arrive_at = spawn_id


func _ready() -> void:
	if data == null:
		# ES-008 "Missing scene": refuse rather than build half a map.
		push_error("GameMap: no MapData injected — use SceneManager.change_map()")
		return
	if data.layers_preset != SUPPORTED_LAYERS_PRESET:
		push_error("GameMap: layers_preset '%s' is not '%s' (MAP_LAYERS.md §2 defines one stack)"
			% [data.layers_preset, SUPPORTED_LAYERS_PRESET])
		return

	_load_geometry()
	_build_interactables()
	_spawn_player()


## Convert an authored tile coordinate to world px.
##
## `docs/20_schemas/map.schema.md:32` fixes the grid ("integers, map-local, top-left origin") and
## MAP_TRAVERSAL.md §1 fixes the entity pivot ("feet-center"), but nothing in the tree connects
## them — filed as a schema issue. M1 assumes **bottom-center**: an entity placed on tile (x, y)
## stands on that cell's floor, which is the only reading under which an authored spawn point
## puts the player's feet on the ground rather than a tile inside it or a tile above it.
static func tile_to_world(tile: Vector2i) -> Vector2:
	return Vector2(
		float(tile.x) * Traversal.TILE_PX + Traversal.TILE_PX * 0.5,
		float(tile.y) * Traversal.TILE_PX + Traversal.TILE_PX)


## The map's bounds rect in px, from `size_tiles`. CAMERA.md §4 consumes it.
func bounds_px() -> Rect2:
	var w := float(data.size_tiles.get("w", 0)) * Traversal.TILE_PX
	var h := float(data.size_tiles.get("h", 0)) * Traversal.TILE_PX
	return Rect2(Vector2.ZERO, Vector2(w, h))


func _load_geometry() -> void:
	var path := GEOMETRY_PATH % data.id
	if not ResourceLoader.exists(path):
		# Quarantine, not crash: a map with no authored geometry is a content gap, and ES-008's
		# stance for content is "keep the session alive". It is visibly wrong — you fall.
		push_error("GameMap: no geometry at %s for map '%s'" % [path, data.id])
		return
	_geometry_root.add_child((load(path) as PackedScene).instantiate())


## Builds every `climbable` from `MapData.interactables`. MAP_INTERACTABLES.md §3: rope and
## ladder are "mechanically identical placements of the single climbing state — the only
## difference is which visual asset renders on the `climbable` (layer 8) shape", so `visual` is
## not read here at all.
func _build_interactables() -> void:
	for row: Dictionary in data.interactables:
		if String(row.get("type", "")) != "climbable":
			continue
		_interactables.add_child(make_climbable(row))


## Build one `climbable` Area2D from an authored `interactables[]` row. Static so
## `tests/test_movement.gd` exercises the real construction rather than a copy of it that could
## drift — the rope's position and extent are what the climb assertions measure against.
static func make_climbable(row: Dictionary) -> Area2D:
	var params: Dictionary = row.get("params", {})
	var rect: Dictionary = params.get("rect_tiles", {})
	var w := float(rect.get("w", 1)) * Traversal.TILE_PX
	var h := float(rect.get("h", 1)) * Traversal.TILE_PX

	var area := Area2D.new()
	area.name = String(row.get("id", "climbable"))
	area.collision_layer = Layers.Mask.CLIMBABLE
	area.collision_mask = 0
	area.monitoring = false  # sensed by the player, never sensing

	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2(w, h)
	shape.shape = box
	area.add_child(shape)

	# `rect_tiles` is a top-left origin rect (map.schema.md), and a CollisionShape2D is centered.
	area.position = Vector2(
		float(rect.get("x", 0)) * Traversal.TILE_PX + w * 0.5,
		float(rect.get("y", 0)) * Traversal.TILE_PX + h * 0.5)
	return area


func _spawn_player() -> void:
	_player = PLAYER_SCENE.instantiate()
	_player.global_position = _spawn_position()
	_entities.add_child(_player)
	var camera: PlayerCamera = _player.get_node("%Camera2D")
	camera.set_map_bounds(bounds_px())
	camera.make_current()


## The arriving spawn point, or `main` when none was requested or the requested one is absent.
func _spawn_position() -> Vector2:
	var wanted := arrive_at
	var fallback := Vector2.ZERO
	var found_fallback := false
	for row: Dictionary in data.spawn_points:
		var tile_row: Array = row.get("tile", [0, 0])
		var world := tile_to_world(Vector2i(int(tile_row[0]), int(tile_row[1])))
		if StringName(row.get("id", "")) == wanted:
			return world
		if String(row.get("id", "")) == "main":
			fallback = world
			found_fallback = true
	if not found_fallback:
		# map.schema.md requires every map to author `main`, so this is a content bug.
		push_error("GameMap: map '%s' authors no 'main' spawn point" % data.id)
	return fallback
