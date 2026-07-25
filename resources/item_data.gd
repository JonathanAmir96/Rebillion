class_name ItemData
extends Resource

## One item **batch table** (`item_table_<stem>`). Shape owned by
## `docs/20_schemas/item.schema.md`; this class restates no rule (CLAUDE.md Law 2) and is that
## schema's Fields table as code (CODING_PASS_BRIEF §3).
##
## Items are authored many-rows-per-file (`10_systems/ITEMS.md` §12), so one `ItemData` holds a
## whole table and `Database.get_item(id)` indexes the individual `items[]` rows.
## Immutable at runtime.

## item.schema.md Table (file) level — `id`. `item_table_<this file's stem>`.
@export var id: String = ""
## item.schema.md Table (file) level — `schema`.
@export var schema: String = ""
## item.schema.md Table (file) level — `references`.
@export var references: Array = []
## item.schema.md Table (file) level — `items`. One row per item; the row field tables (common /
## `equip` only / `use` only / `etc` only) are that schema's, never restated here.
@export var items: Array = []
