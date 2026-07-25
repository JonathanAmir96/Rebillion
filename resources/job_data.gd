class_name JobData
extends Resource

## One job (`job_*`). Shape owned by `docs/20_schemas/job.schema.md`; this class restates no rule
## (CLAUDE.md Law 2). Immutable at runtime.
##
## CODING_PASS_BRIEF §3 marks jobs "(generated, not `50_content/`)" and no generator or job YAML
## exists in the tree yet, so `Database` boots with an empty job table. The class exists because
## §3's eight-Resource contract requires it; the missing content source is tracked as a GitHub
## issue rather than invented here.

## job.schema.md Fields — `id`.
@export var id: String = ""
## job.schema.md Fields — `name`.
@export var name: String = ""
## job.schema.md Fields — `line`. GLOSSARY Job lines.
@export var line: String = ""
## job.schema.md Fields — `tier`. `novice` / `first` / `second` per that schema's Enums.
@export var tier: String = ""
## job.schema.md Fields — `spec`. Required iff `tier: second`; forbidden otherwise.
@export var spec: String = ""
## job.schema.md Fields — `advancement_level`.
@export var advancement_level: int = 0
## job.schema.md Fields — `weapon_types`. Omitted for novice.
@export var weapon_types: Array = []
## job.schema.md Fields — `stat_growth` (`main_primary`/`base_primaries`/`growth_rows`/
## `free_points_per_level`); `10_systems/STATS.md` owns the numbers.
@export var stat_growth: Dictionary = {}
## job.schema.md Fields — `skills`. Skill ids this job grants.
@export var skills: Array = []
## job.schema.md Fields — `advancement` (`requires_prior`/`trainer_town`/`quest`/`trainer_npc`).
@export var advancement: Dictionary = {}
