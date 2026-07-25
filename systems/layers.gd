class_name Layers
extends RefCounted

## The nine canonical collision layers, as masks.
##
## Registry: `docs/15_maps_system/MAP_LAYERS.md` §2.1, locked by
## `docs/30_engineering/ENGINEERING_STANDARDS.md` ("Collision layers (canonical, expose as a
## `Layers` enum — no raw bits in scripts)"). `project.godot`'s `[layer_names]` block is the
## editor-side mirror of this enum; the two are the same list and must change together.
##
## Godot numbers collision layers from 1 in the inspector and from bit 0 in the mask, so layer
## N is `1 << (N - 1)`. That off-by-one is the reason this file exists: a script writing `8`
## meaning "layer 8 climbable" would silently select layer 4 (`monster_body`).
##
## Layers 1, 2 and 8 belong to `TileMapLayer`s; 3-7 and 9 belong to entity nodes
## (`MAP_LAYERS.md` §3). Do not conflate these with the four *depth* layers of §1 — those are
## parallax bands and only one of them has physics at all.

enum Mask {
	WORLD = 1 << 0,           ## layer 1 — solid ground/walls (`TileMapLayer terrain`)
	ONE_WAY = 1 << 1,         ## layer 2 — drop-through platforms (MAP_TRAVERSAL §3)
	PLAYER_BODY = 1 << 2,     ## layer 3 — the player's `CharacterBody2D`
	MONSTER_BODY = 1 << 3,    ## layer 4 — monster bodies (M2)
	PLAYER_HIT = 1 << 4,      ## layer 5 — player hitbox (M2)
	MONSTER_HIT = 1 << 5,     ## layer 6 — monster hitbox (M2)
	PICKUPS = 1 << 6,         ## layer 7 — `loot_drop` (MAP_INTERACTABLES §5)
	CLIMBABLE = 1 << 7,       ## layer 8 — ropes and ladders (MAP_TRAVERSAL §4)
	INTERACTABLE = 1 << 8,    ## layer 9 — every other MAP_INTERACTABLES type
}
