class_name QuestData
extends Resource

## One quest (`quest_NNN`). Shape owned by `docs/20_schemas/quest.schema.md`; this class restates
## no rule (CLAUDE.md Law 2). Immutable at runtime.

## quest.schema.md Fields — `id`.
@export var id: String = ""
## quest.schema.md Fields — `schema`.
@export var schema: String = ""
## quest.schema.md Fields — `references`.
@export var references: Array = []
## quest.schema.md Fields — `name`.
@export var name: String = ""
## quest.schema.md Fields — `region`. GLOSSARY region slug.
@export var region: String = ""
## quest.schema.md Fields — `quest_type`.
@export var quest_type: String = ""
## quest.schema.md Fields — `giver_npc`. `npc_NNN`.
@export var giver_npc: String = ""
## quest.schema.md Fields — `turn_in_npc`. Optional; absent = turn in to `giver_npc`.
@export var turn_in_npc: String = ""
## quest.schema.md Fields — `level_requirement`.
@export var level_requirement: int = 0
## quest.schema.md Fields — `recommended_level`.
@export var recommended_level: int = 0
## quest.schema.md Fields — `prereqs`. Optional; prior `quest_NNN` ids.
@export var prereqs: Array = []
## quest.schema.md Fields — `steps`. Rows per that schema's sub-table.
@export var steps: Array = []
## quest.schema.md Fields — `rewards` (`exp`/`shards`/`items`).
@export var rewards: Dictionary = {}
## quest.schema.md Fields — `flavor`.
@export var flavor: String = ""
## quest.schema.md Fields — `offer_text`.
@export var offer_text: String = ""
## quest.schema.md Fields — `complete_text`.
@export var complete_text: String = ""
