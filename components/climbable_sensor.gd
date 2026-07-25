class_name ClimbableSensor
extends Area2D

## Detects overlap with `climbable` (layer 8) shapes, once, for every entity that can climb.
##
## `docs/30_engineering/ENGINEERING_STANDARDS.md`: "One-way platforms + climbables implemented
## once in components." `docs/15_maps_system/MAP_TRAVERSAL.md` §4: ropes and ladders are "the
## *same* mechanic with a different visual dressing ... there is no separate rope-swing physics
## or ladder-specific code path" — so this component knows nothing about `visual`.
##
## It reports geometry only. Whether to mount is the climb state's decision, because the mount
## rule is an input rule, not an overlap rule.

var _overlaps: Array[Area2D] = []


func _ready() -> void:
	# Sense layer 8 only; occupy nothing. A sensor that lived on a layer could be collided with.
	collision_layer = 0
	collision_mask = Layers.Mask.CLIMBABLE
	monitorable = false
	area_entered.connect(_on_area_entered)
	area_exited.connect(_on_area_exited)


func _exit_tree() -> void:
	# ENGINEERING_STANDARDS "disconnect signals on teardown".
	if area_entered.is_connected(_on_area_entered):
		area_entered.disconnect(_on_area_entered)
	if area_exited.is_connected(_on_area_exited):
		area_exited.disconnect(_on_area_exited)
	_overlaps.clear()


## True while any climbable shape overlaps.
func is_overlapping() -> bool:
	return not _overlaps.is_empty()


## Vertical extent of the overlapped climbable, in global px, as `{top, bottom}`.
##
## MAP_TRAVERSAL §4's auto-dismount fires at "either end of the climbable shape's vertical
## extent", so the state needs the shape's bounds rather than its own position.
func extent() -> Dictionary:
	if _overlaps.is_empty():
		return {}
	var rect := _global_rect_of(_overlaps[0])
	return {"top": rect.position.y, "bottom": rect.end.y, "center_x": rect.get_center().x}


func _on_area_entered(area: Area2D) -> void:
	if not _overlaps.has(area):
		_overlaps.append(area)


func _on_area_exited(area: Area2D) -> void:
	_overlaps.erase(area)


func _global_rect_of(area: Area2D) -> Rect2:
	for child: Node in area.get_children():
		var collision := child as CollisionShape2D
		if collision == null:
			continue
		var box := collision.shape as RectangleShape2D
		if box == null:
			continue
		var box_size: Vector2 = box.size
		var origin: Vector2 = collision.global_position - box_size * 0.5
		return Rect2(origin, box_size)
	return Rect2(area.global_position, Vector2.ZERO)
