extends CanvasItem
## Tints this node, and everything inside it, for the time of day.
##
## Put the witch, props and ground inside a node with this script and they
## will turn orange at sunset and blue at night. The colours themselves live
## in scripts/autoload/time_of_day.gd (TINTS).
##
## Background pictures that already have a version for each time of day
## (see time_sprite.gd) should NOT go inside this node, or they get tinted twice.

## Turn off for places the sun never reaches (like the sewer): then the
## node always uses fixed_tint instead.
@export var follow_time_of_day := true
@export var fixed_tint := Color(1, 1, 1)


func _ready() -> void:
	add_to_group("time_tint")
	TimeOfDay.time_changed.connect(_apply.unbind(1))
	_apply()


func current_tint() -> Color:
	return TimeOfDay.tint() if follow_time_of_day else fixed_tint


func _apply() -> void:
	modulate = current_tint()
