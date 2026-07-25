class_name MonsterData
extends Resource

## One monster (`mob_NNN`). Shape owned by `docs/20_schemas/monster.schema.md` — this class
## restates no rule and no number (CLAUDE.md Law 2); it is the schema's Fields table as code
## (`docs/30_engineering/CODING_PASS_BRIEF.md` §3).
##
## Immutable at runtime (CODING_PASS_BRIEF §3): a live monster holds a reference to this plus
## its own mutable state. Never mutate a loaded instance.

## monster.schema.md Fields — `id`. `mob_NNN`, immutable, in-block per docs/ID_REGISTRY.md.
@export var id: String = ""
## monster.schema.md Fields — `schema`. Literal `20_schemas/monster.schema.md`.
@export var schema: String = ""
## monster.schema.md Fields — `references`. Bare system-doc names.
@export var references: Array = []
## monster.schema.md Fields — `name`. Display name.
@export var name: String = ""
## monster.schema.md Enums — `tier`. `normal` | `elite` | `boss` (this schema owns the enum).
@export var tier: String = ""
## monster.schema.md Fields — `element`. Primary element; registry `10_systems/ELEMENTS.md`.
@export var element: String = ""
## monster.schema.md Fields — `weak_to`. Optional, default `[]`.
@export var weak_to: Array = []
## monster.schema.md Fields — `resists`. Optional, default `[]`.
@export var resists: Array = []
## monster.schema.md Fields — `immune_to`. Optional, default `[]`.
@export var immune_to: Array = []
## monster.schema.md Fields — `level`.
@export var level: int = 0
## monster.schema.md Fields — `size_class`. Registry `40_assets/ART_BIBLE.yaml` sizing.
@export var size_class: String = ""
## monster.schema.md Fields — `stats` (map). Sub-fields `life`/`power`/`spellpower`/`armor`/
## `warding`/`precision`/`evasion`/`exp`; the §13 budget is the owner doc's, never restated here.
@export var stats: Dictionary = {}
## monster.schema.md Fields — `ai_profile`. Registry `10_systems/AI_BEHAVIOR.md`.
@export var ai_profile: String = ""
## monster.schema.md Fields — `ai_params`. Optional profile-tunable overrides.
@export var ai_params: Dictionary = {}
## monster.schema.md Fields — `abilities`. Elite/boss only; rows per that schema's sub-table.
@export var abilities: Array = []
## monster.schema.md Fields — `phases`. `boss_scripted` only.
@export var phases: Array = []
## monster.schema.md Fields — `animation_states`. Registry `40_assets/ANIMATION_STATES.md`.
@export var animation_states: Array = []
## monster.schema.md Fields — `animation_notes`. Optional; keys ⊆ `animation_states` (rule 11).
@export var animation_notes: Dictionary = {}
## monster.schema.md Fields — `drop_table`. `drop_mob_<this mob's NNN>` (rule 9).
@export var drop_table: String = ""
## monster.schema.md Fields — `respawn_override`. Optional; absent inherits `10_systems/SPAWN.md`
## §3's tier default. Negative marks absent — the schema's "omit to inherit". `NAN` would read
## more honestly but cannot survive a JSON hop, and the round-trip test transports this field.
@export var respawn_override: float = -1.0
## monster.schema.md Fields — `summon_owner`. Optional; `player` | `mob` on summon templates.
@export var summon_owner: String = ""
## monster.schema.md Fields — `flavor`.
@export var flavor: String = ""
