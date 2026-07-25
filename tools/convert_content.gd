@tool
extends EditorScript

## Editor-side entry point for the YAML -> `.tres` content build step
## (`docs/30_engineering/CODING_PASS_BRIEF.md` §2: "a Godot `@tool` script, editor-side, never
## shipped"). Run it from the editor: File -> Run (Ctrl+Shift+X) with this script open.
##
## The conversion itself is `tools/yaml_to_tres.py`, which also gates on `tools/validate.py`.
## Godot ships no YAML parser, and the validator that must run first is already Python — writing
## a second YAML parser in GDScript would create exactly the drift the single gate exists to
## prevent. CI calls the Python directly; this is the same step with an editor button on it.


func _run() -> void:
	var output: Array = []
	var exit_code := OS.execute(
		"python3",
		[ProjectSettings.globalize_path("res://tools/yaml_to_tres.py")],
		output,
		true
	)
	for line: String in output:
		print(line)
	if exit_code != 0:
		# §2 / ES-008: a build that cannot convert never ships. Never emit a stub `.tres`.
		push_error("convert_content: yaml_to_tres.py exited %d — conversion aborted." % exit_code)
		return
	EditorInterface.get_resource_filesystem().scan()
	print("convert_content: done. `data/` is a committed build artifact — do not hand-edit.")
