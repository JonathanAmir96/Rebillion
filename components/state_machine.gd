class_name StateMachine
extends Node

## Explicit hierarchical state machine.
##
## `docs/30_engineering/ENGINEERING_STANDARDS.md` "State machines": "explicit hierarchical SM
## node; states are separate scripts named with `StringName` consts." Shared behavior lives in
## components, not in the entity script.
##
## Hierarchy is expressed by a state naming its `parent_state()`. It is not decoration: `walk`
## and `idle` are both grounded, so a rule that belongs to "being on the ground" is written once
## on the parent and inherited, rather than copied into each leaf and drifting.
##
## The machine owns transitions; states *request* them by returning a `StringName` from
## `physics_update()`. A state never calls `transition_to()` on the machine directly, so there is
## exactly one place a transition can happen and it cannot recurse mid-update.

## Emitted after a transition completes. Ids only, never node references
## (ENGINEERING_STANDARDS "signals up, calls down").
signal state_changed(from: StringName, to: StringName)

const NONE := &""

@export var initial_state: StringName = &"idle"

var current: StringName = NONE

var _states: Dictionary = {}
var _owner_entity: Node = null


## Register the state children and enter `initial_state`. Called by the entity, not `_ready`,
## so the entity can inject itself first (ENGINEERING_STANDARDS "components ... injection").
func setup(entity: Node) -> void:
	_owner_entity = entity
	for child in get_children():
		if child is EntityState:
			_states[child.state_name()] = child
			child.setup(entity, self)
	if not _states.has(initial_state):
		push_error("StateMachine: initial_state '%s' has no matching child state" % initial_state)
		return
	current = initial_state
	_states[current].enter(NONE)


## Advance the machine one physics tick. Gameplay runs in `_physics_process`
## (ENGINEERING_STANDARDS "Performance").
func physics_update(delta: float) -> void:
	if current == NONE:
		return
	var requested: StringName = _states[current].physics_update(delta)
	if requested != NONE and requested != current:
		_transition_to(requested)


## True when `state` is the current state or one of its ancestors — the point of the hierarchy.
## `is_in(&"grounded")` is true in both `idle` and `walk` without either naming the other.
func is_in(state: StringName) -> bool:
	var probe := current
	while probe != NONE:
		if probe == state:
			return true
		probe = _states[probe].parent_state() if _states.has(probe) else NONE
	return false


func _transition_to(next: StringName) -> void:
	if not _states.has(next):
		push_error("StateMachine: no state '%s' (requested from '%s')" % [next, current])
		return
	var previous := current
	_states[previous].exit(next)
	current = next
	_states[next].enter(previous)
	state_changed.emit(previous, next)
