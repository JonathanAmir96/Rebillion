extends Node

## Content lookups, read-only. API owned by `docs/30_engineering/CODING_PASS_BRIEF.md` §4.2.
##
## Loads once at boot from `data/` (the committed `.tres` build artifacts, §2) and is never
## mutated afterwards. Runtime never sees YAML.
##
## Unknown-id behavior is the **error-contract table** in
## `docs/30_engineering/ENGINEERING_STANDARDS.md` (ES-008), not §4.2's older "always hard-error"
## wording: dev `assert`s, prod quarantines — logs once per unique id and returns the type's
## placeholder Resource, visibly wrong but never `null`. Same call site, both builds.

## `data/` subdirectory -> the getter's table. Mirrors CODING_PASS_BRIEF §3's schema table.
const _TABLES: Dictionary = {
	&"monsters": &"_monsters",
	&"maps": &"_maps",
	&"items": &"_items",
	&"skills": &"_skills",
	&"quests": &"_quests",
	&"npcs": &"_npcs",
	&"drop_tables": &"_drop_tables",
}

## Cross-references checked on load, mirroring `docs/VALIDATION.md` check 2. The full check is
## the validator's and gates the build; this is the subset that would otherwise reach gameplay as
## a silent `null`. Rows: [source table, field path, target table].
const _REFS: Array = [
	[&"_monsters", &"drop_table", &"_drop_tables"],
	[&"_npcs", &"map", &"_maps"],
	[&"_quests", &"giver_npc", &"_npcs"],
	[&"_quests", &"turn_in_npc", &"_npcs"],
]

var _monsters: Dictionary = {}
var _maps: Dictionary = {}
var _items: Dictionary = {}
var _skills: Dictionary = {}
var _quests: Dictionary = {}
var _npcs: Dictionary = {}
var _drop_tables: Dictionary = {}
## CODING_PASS_BRIEF §3 marks jobs "(generated, not `50_content/`)". No generator and no job YAML
## exist in the tree, so this table boots empty rather than being invented here.
var _jobs: Dictionary = {}

var _placeholders: Dictionary = {}
var _quarantined: Dictionary = {}

## Total content resources loaded at boot. The count equality M0's DoD gates on lives in
## `tools/yaml_to_tres.py`; this is the runtime's own tally of what it actually loaded.
var loaded_count: int = 0


func _ready() -> void:
	_build_placeholders()
	for dir_name: StringName in _TABLES:
		var table: Dictionary = get(_TABLES[dir_name])
		_load_dir("res://data/%s" % dir_name, table)
		loaded_count += table.size()
	_validate_references()


func _build_placeholders() -> void:
	# ES-008: "A placeholder Resource ... is *required* to exist for every type, or quarantine is
	# a crash by another name." Built in code so no hand-authored .tres sits in `data/` next to
	# generated ones (§2: never hand-edit a .tres).
	_placeholders = {
		&"_monsters": MonsterData.new(),
		&"_maps": MapData.new(),
		&"_items": ItemData.new(),
		&"_skills": SkillData.new(),
		&"_quests": QuestData.new(),
		&"_npcs": NpcData.new(),
		&"_drop_tables": DropTableData.new(),
		&"_jobs": JobData.new(),
	}
	for key: StringName in _placeholders:
		var res: Resource = _placeholders[key]
		res.id = "MISSING"
		if &"name" in res:
			res.name = "MISSING CONTENT"


func _load_dir(path: String, table: Dictionary) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		push_error("Database: %s is missing. Run tools/yaml_to_tres.py (CODING_PASS_BRIEF §2)." % path)
		return
	for file_name in dir.get_files():
		# Exported builds rename .tres to .remap; ResourceLoader resolves the original path.
		if not file_name.ends_with(".tres") and not file_name.ends_with(".tres.remap"):
			continue
		var res_path := "%s/%s" % [path, file_name.trim_suffix(".remap")]
		var res: Resource = ResourceLoader.load(res_path)
		if res == null:
			push_error("Database: failed to load %s" % res_path)
			continue
		table[StringName(res.id)] = res


func _validate_references() -> void:
	for row: Array in _REFS:
		var source: Dictionary = get(row[0])
		var target: Dictionary = get(row[2])
		var field: StringName = row[1]
		for key: StringName in source.keys():
			var value: String = source[key].get(field)
			if value.is_empty():
				continue  # optional field, absent
			if target.has(StringName(value)):
				continue
			_drop_row(source, key, field, value)
	for key: StringName in _maps.keys():
		# The referencing *row* for a portal is the portal, not the map that holds it
		# (ES-008 "drop the referencing row"). Erasing the map instead cascades: the next map
		# whose portal targets the erased one fails too, and so on in `DirAccess` order.
		var portals: Array = _maps[key].portals
		for portal: Dictionary in portals.duplicate():
			var target_map: String = portal.get("target_map", "")
			if target_map.is_empty() or _maps.has(StringName(target_map)):
				continue
			_broken_reference("%s.portals.target_map" % key, target_map)
			portals.erase(portal)


## Fail loud in dev, loud-and-continue in prod (ENGINEERING_STANDARDS directive 7 + ES-008).
##
## The `assert` lives here, alone, on purpose. A failed `assert` in a debug build does not halt —
## it raises a SCRIPT ERROR and returns from the *enclosing* function with the return type's
## default. Written inline, it therefore skipped the quarantine `return` below and handed callers
## the bare `null` ES-008 outlaws, making dev and prod two different code paths. Contained in a
## `void` helper it unwinds only this function, so both builds execute one path.
func _fail(message: String) -> void:
	push_error(message)
	assert(false, message)


func _broken_reference(where: String, value: String) -> void:
	# ES-008 "Broken reference inside a loaded Resource": drop the referencing row, log once,
	# boot continues without it.
	_fail("Database: %s -> '%s' does not resolve (VALIDATION.md check 2)" % [where, value])


func _drop_row(table: Dictionary, key: StringName, field: StringName, value: String) -> void:
	_broken_reference("%s.%s" % [key, field], value)
	table.erase(key)


func _lookup(table_key: StringName, id: StringName) -> Resource:
	var table: Dictionary = get(table_key)
	var found: Variant = table.get(id)
	if found != null:
		return found
	var quarantine_key := "%s/%s" % [table_key, id]
	if not _quarantined.has(quarantine_key):
		_quarantined[quarantine_key] = true
		_fail("Database: unknown id '%s' in %s — quarantined (ENGINEERING_STANDARDS ES-008)" % [id, table_key])
	return _placeholders[table_key]


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008 (dev assert / prod quarantine).
func get_monster(id: StringName) -> MonsterData:
	return _lookup(&"_monsters", id) as MonsterData


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008.
func get_map(id: StringName) -> MapData:
	return _lookup(&"_maps", id) as MapData


## CODING_PASS_BRIEF §4.2. Keyed by the resource's own `id` — for items that is the **table** id
## (`item_table_weapons`), because `20_schemas/item.schema.md` authors items as batch tables and
## §3 maps one file to one `ItemData`. Row-id lookups have no getter; see issue #61.
func get_item(id: StringName) -> ItemData:
	return _lookup(&"_items", id) as ItemData


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008.
func get_skill(id: StringName) -> SkillData:
	return _lookup(&"_skills", id) as SkillData


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008.
func get_quest(id: StringName) -> QuestData:
	return _lookup(&"_quests", id) as QuestData


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008.
func get_npc(id: StringName) -> NpcData:
	return _lookup(&"_npcs", id) as NpcData


## CODING_PASS_BRIEF §4.2. Unknown id: ES-008.
func get_drop_table(id: StringName) -> DropTableData:
	return _lookup(&"_drop_tables", id) as DropTableData


## CODING_PASS_BRIEF §4.2. The job table has no content source yet (§3: "generated, not
## 50_content/"), so every call quarantines until a generator lands. Tracked as issue #62.
func get_job(id: StringName) -> JobData:
	return _lookup(&"_jobs", id) as JobData
