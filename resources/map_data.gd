class_name MapData
extends Resource

## One map (`map_NNN`). Shape owned by `docs/20_schemas/map.schema.md`; this class restates no
## rule (CLAUDE.md Law 2) and is the schema's Fields table as code (CODING_PASS_BRIEF §3).
## Immutable at runtime.

## map.schema.md Fields — `id`. `map_NNN`, in its region block per docs/ID_REGISTRY.md.
@export var id: String = ""
## map.schema.md Fields — `schema`.
@export var schema: String = ""
## map.schema.md Fields — `references`.
@export var references: Array = []
## map.schema.md Fields — `name`. Display name (`15_maps_system/MAPS_SYSTEM.md` §3).
@export var name: String = ""
## map.schema.md Fields — `region`. GLOSSARY region slug.
@export var region: String = ""
## map.schema.md Fields — `map_type`. Registry `15_maps_system/MAPS_SYSTEM.md` §2.
@export var map_type: String = ""
## map.schema.md Fields — `level_band` (`{min, max}`).
@export var level_band: Dictionary = {}
## map.schema.md Fields — `biome`.
@export var biome: String = ""
## map.schema.md Fields — `tileset`. One tileset per biome (`docs/VALIDATION.md` §3).
@export var tileset: String = ""
## map.schema.md Fields — `size_tiles`.
@export var size_tiles: Dictionary = {}
## map.schema.md Fields — `water_physics`. Optional.
@export var water_physics: bool = false
## map.schema.md Fields — `bgm`.
@export var bgm: String = ""
## map.schema.md Fields — `ambience`. Optional.
@export var ambience: Array = []
## map.schema.md Fields — `layers_preset`. Registry `15_maps_system/MAP_LAYERS.md`.
@export var layers_preset: String = ""
## map.schema.md Fields — `spawn_points`. Rows per that schema's sub-table.
@export var spawn_points: Array = []
## map.schema.md Fields — `portals`. Rows per that schema's sub-table.
@export var portals: Array = []
## map.schema.md Fields — `moving_platforms`. Optional.
@export var moving_platforms: Array = []
## map.schema.md Fields — `spawn_zones`. Optional; drives `10_systems/SPAWN.md`.
@export var spawn_zones: Array = []
## map.schema.md Fields — `interactables`. Optional; `15_maps_system/MAP_INTERACTABLES.md`.
@export var interactables: Array = []
## map.schema.md Fields — `npcs`. Optional; `npc_NNN` placements.
@export var npcs: Array = []
## map.schema.md Fields — `platform_brief`. Optional authoring prose.
@export var platform_brief: String = ""
## map.schema.md Fields — `arena_config`. Optional; raid/boss arenas.
@export var arena_config: Dictionary = {}
## map.schema.md Fields — `flavor`.
@export var flavor: String = ""
## map.schema.md Fields — `world_map`. Optional `hide`|`show` override; absent = derived from
## `map_type` per `10_systems/WORLD_MAP.md` §2 (that doc owns the rule, not this class).
@export var world_map: String = ""
