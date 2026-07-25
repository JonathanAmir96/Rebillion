class_name DropTableData
extends Resource

## One drop table — either a per-monster table (`drop_mob_NNN`, `owner` + `rows`) or a shared
## pool file (`pools`). Shape owned by `docs/20_schemas/drop_table.schema.md`; this class restates
## no rule (CLAUDE.md Law 2). Immutable at runtime.

## drop_table.schema.md Fields — `id`.
@export var id: String = ""
## drop_table.schema.md Fields — `schema`.
@export var schema: String = ""
## drop_table.schema.md Fields — `references`.
@export var references: Array = []
## drop_table.schema.md Fields — `owner`. The `mob_NNN` this table belongs to (per-mob files).
@export var owner: String = ""
## drop_table.schema.md Fields — `rows`. Rows per that schema's sub-table (`ref`/`chance`/
## `qty_min`/`qty_max`/`rarity_source`/`first_clear_guaranteed`).
@export var rows: Array = []
## drop_table.schema.md Fields — `pools`. Shared pool definitions (pool files only).
@export var pools: Array = []
