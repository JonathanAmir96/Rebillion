class_name EntityState
extends Node

## Base class for one state in a `StateMachine`.
##
## Every state is its own script named with a `StringName` const
## (`docs/30_engineering/ENGINEERING_STANDARDS.md` "State machines"). The const is the identity —
## the node name is not, so renaming a node in the editor cannot silently break a transition.
##
## State tokens come from the closed animation-state set in `docs/00_vision/GLOSSARY.md`
## ("Player sprite / animation states"), which `docs/40_assets/ANIMATION_STATES.md` calls "the
## complete, closed set; no entity of any kind uses a 13th token, and no doc may invent one" and
## `tools/validate.py` enforces. Note in particular that grounded horizontal locomotion is
## `walk`, not `run` — ANIMATION_STATES.md §5 defines `walk` as "Grounded horizontal locomotion:
## player run input". `run_speed` is the constant; `walk` is the state.

var entity: Node = null
var machine: StateMachine = null


## Injected by `StateMachine.setup`.
func setup(owner_entity: Node, owning_machine: StateMachine) -> void:
	entity = owner_entity
	machine = owning_machine


## This state's identity. Override with a `StringName` const.
func state_name() -> StringName:
	push_error("EntityState: %s does not declare state_name()" % get_script().resource_path)
	return &""


## The state this one nests inside, or `&""` for a root state. Hierarchy lets a shared rule be
## written once — see `StateMachine.is_in`.
func parent_state() -> StringName:
	return &""


## Called once on entry. `from` is `&""` for the initial state.
func enter(_from: StringName) -> void:
	pass


## Called once on exit.
func exit(_to: StringName) -> void:
	pass


## One physics tick. Return a `StringName` to request a transition, or `&""` to stay.
func physics_update(_delta: float) -> StringName:
	return &""
