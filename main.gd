extends Node

## M0 boot scene. The milestone is "the project exists, the content pipeline works, and
## `Database` can hand any content file to code that does not exist yet"
## (`docs/30_engineering/CODING_PASS_BRIEF.md` §5, M0 row), so this reports what loaded and stops.
##
## M1 replaces it with a real first map (§5, M1 row). Nothing here is a system.


func _ready() -> void:
	print("Rebillion M0 — Database loaded %d content resources." % Database.loaded_count)
	print("Rng run_seed = 0x%08X across %d ES-007 streams." % [Rng.run_seed, Rng.STREAMS.size()])
