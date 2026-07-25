class_name SkillData
extends Resource

## One skill (`skill_<line>_NNN`). Shape owned by `docs/20_schemas/skill.schema.md`; this class
## restates no rule (CLAUDE.md Law 2). Immutable at runtime.

## skill.schema.md Fields — `id`.
@export var id: String = ""
## skill.schema.md Fields — `schema`.
@export var schema: String = ""
## skill.schema.md Fields — `references`.
@export var references: Array = []
## skill.schema.md Fields — `name`.
@export var name: String = ""
## skill.schema.md Fields — `line`. Registry `10_systems/JOBS.md` / GLOSSARY Job lines.
@export var line: String = ""
## skill.schema.md Fields — `tier`.
@export var tier: String = ""
## skill.schema.md Fields — `kind`. Active/passive/toggle per that schema's Enums.
@export var kind: String = ""
## skill.schema.md Fields — `targeting`. **token OR map** — the schema allows both spellings, so
## this stays `Variant`; narrowing it here would make the Resource disagree with the schema.
@export var targeting: Variant = null
## skill.schema.md Fields — `cost` (`{essence: int}`).
@export var cost: Dictionary = {}
## skill.schema.md Fields — `cooldown` (seconds).
@export var cooldown: float = 0.0
## skill.schema.md Fields — `max_level`.
@export var max_level: int = 0
## skill.schema.md Fields — `prerequisites`. Optional; rows `{skill, min_rank}`.
@export var prerequisites: Array = []
## skill.schema.md Fields — `level_data`. Per-rank rows; sub-fields are that schema's.
@export var level_data: Array = []
## skill.schema.md Fields — `animation`. `<skill_id>_cast`, actives only
## (`docs/VALIDATION.md` §6 / `40_assets/SKILL_ANIMATION.md`).
@export var animation: String = ""
## skill.schema.md Fields — `flavor`.
@export var flavor: String = ""
