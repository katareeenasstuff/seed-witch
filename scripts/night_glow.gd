extends CanvasItem
## Something that glows: lamps, lit windows, glowing mushrooms...
##
## It fades in for the evening and night (or always glows if always_on is
## ticked), and can gently pulse. Give it a CanvasItemMaterial with blend mode
## "Add" to make it light up whatever is behind it.
##
## If it sits inside a time-tinted node (time_tint.gd), it cancels out that
## tint, so a lamp still glows bright yellow at night instead of dull blue.

## The glow's own colour (alpha = how strong at full glow).
@export var glow_color := Color(1.0, 0.85, 0.55, 0.8)
## Glow all the time (mushrooms) instead of only in the evening / night.
@export var always_on := false
## How much the brightness wobbles (0 = steady).
@export_range(0.0, 1.0) var pulse_amount := 0.0
## Wobbles per second.
@export var pulse_speed := 1.0

var _strength := 1.0
var _time := 0.0
var _tint_parent: Node = null


func _ready() -> void:
	_time = randf() * 10.0 # so neighbouring glows don't pulse in sync
	var node := get_parent()
	while node:
		if node.is_in_group("time_tint"):
			_tint_parent = node
			break
		node = node.get_parent()
	TimeOfDay.time_changed.connect(_refresh.unbind(1))
	_refresh()


func _refresh() -> void:
	_strength = 1.0 if always_on else TimeOfDay.glow()
	visible = _strength > 0.0
	_update_color()


func _process(delta: float) -> void:
	if pulse_amount > 0.0 and visible:
		_time += delta
		_update_color()


func _update_color() -> void:
	var c := glow_color
	var wobble := 1.0 - pulse_amount * (0.5 + 0.5 * sin(_time * TAU * pulse_speed))
	c.a = glow_color.a * _strength * wobble
	if _tint_parent:
		# Undo the parent's tint: tint * (1 / tint) = 1.
		var t: Color = _tint_parent.current_tint()
		c.r /= max(t.r, 0.05)
		c.g /= max(t.g, 0.05)
		c.b /= max(t.b, 0.05)
	modulate = c
