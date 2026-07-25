extends SceneTree

## Half of issue #51's lossless round-trip test: load every committed `.tres` back through
## Godot's own resource loader and re-serialize each one to a plain dictionary.
##
## `tools/roundtrip_check.py` owns the other half — the deep-equality assertion against the
## source YAML. The split is deliberate: only Godot can prove the `.tres` *loads* as the Resource
## it claims to be, and only Python can read the YAML that is the source of truth. Comparing the
## converter's output to the converter's own input inside one process would prove nothing.
##
## Run: `godot --headless --script tests/dump_resources.gd -- <output.json>`

const DATA_ROOT := "res://data"


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		printerr("usage: godot --headless --script tests/dump_resources.gd -- <output.json>")
		quit(2)
		return

	var out: Dictionary = {}
	var root := DirAccess.open(DATA_ROOT)
	if root == null:
		printerr("dump_resources: %s missing — run tools/yaml_to_tres.py first" % DATA_ROOT)
		quit(2)
		return

	for dir_name in root.get_directories():
		var dir := DirAccess.open("%s/%s" % [DATA_ROOT, dir_name])
		for file_name in dir.get_files():
			if not file_name.ends_with(".tres"):
				continue
			var path := "%s/%s/%s" % [DATA_ROOT, dir_name, file_name]
			var res: Resource = ResourceLoader.load(path)
			if res == null:
				printerr("dump_resources: failed to load %s" % path)
				quit(1)
				return
			var id := String(res.id)
			if out.has(id):
				printerr("dump_resources: duplicate id '%s' at %s" % [id, path])
				quit(1)
				return
			out[id] = _to_dict(res)

	# full_precision, because the whole point is bit-level fidelity: a float rounded to six
	# decimals on the way out would let a truncating converter pass.
	var json := JSON.stringify({"resources": out}, "", true, true)
	var file := FileAccess.open(args[0], FileAccess.WRITE)
	if file == null:
		printerr("dump_resources: cannot write %s" % args[0])
		quit(2)
		return
	file.store_string(json)
	file.close()
	print("dump_resources: %d resources dumped to %s" % [out.size(), args[0]])
	quit(0)


## Every script-declared field, whatever it is. Not a hand-written field list: a dumper that
## enumerated fields by name would skip exactly the field a broken converter dropped.
func _to_dict(res: Resource) -> Dictionary:
	var result: Dictionary = {}
	for property: Dictionary in res.get_property_list():
		if property["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			result[property["name"]] = res.get(property["name"])
	return result
