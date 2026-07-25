class_name NpcData
extends Resource

## One NPC (`npc_NNN`). Shape owned by `docs/20_schemas/npc.schema.md`; this class restates no
## rule (CLAUDE.md Law 2). Immutable at runtime.

## npc.schema.md Fields — `id`.
@export var id: String = ""
## npc.schema.md Fields — `schema`.
@export var schema: String = ""
## npc.schema.md Fields — `references`.
@export var references: Array = []
## npc.schema.md Fields — `name`.
@export var name: String = ""
## npc.schema.md Fields — `region`. GLOSSARY region slug.
@export var region: String = ""
## npc.schema.md Fields — `map`. The `map_NNN` this NPC stands on.
@export var map: String = ""
## npc.schema.md Fields — `role`.
@export var role: String = ""
## npc.schema.md Fields — `shop`. Optional; vendor inventory.
@export var shop: Dictionary = {}
## npc.schema.md Fields — `services`. Optional; service tokens.
@export var services: Array = []
## npc.schema.md Fields — `dialog` (`greeting`/`idle`/`farewell`).
@export var dialog: Dictionary = {}
## npc.schema.md Fields — `portrait`.
@export var portrait: String = ""
## npc.schema.md Fields — `flavor`.
@export var flavor: String = ""
