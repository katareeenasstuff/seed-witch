extends CanvasLayer
## The little text in the top-left corner: area name and time of day.
## A CanvasLayer stays fixed on the screen even when the camera moves.

var _area_name := ""


func _ready() -> void:
	TimeOfDay.time_changed.connect(_refresh.unbind(1))
	_refresh()


func set_area_name(text: String) -> void:
	_area_name = text
	_refresh()


func _refresh() -> void:
	$Label.text = "%s  -  %s  [T]" % [_area_name, TimeOfDay.time_name().capitalize()]
