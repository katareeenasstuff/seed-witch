extends Sprite2D
## A picture with a different version for each time of day.
##
## Drop your PNGs into the four slots in the Inspector. If you only have
## one picture, put it in "Texture" (the normal Sprite2D slot) and leave
## the four slots empty: it will be tinted automatically instead.

@export var morning: Texture2D
@export var midday: Texture2D
@export var evening: Texture2D
@export var night: Texture2D


func _ready() -> void:
	TimeOfDay.time_changed.connect(_apply.unbind(1))
	_apply()


func _apply() -> void:
	var versions: Array = [morning, midday, evening, night]
	var picked: Texture2D = versions[TimeOfDay.current]
	if picked:
		texture = picked
		self_modulate = Color.WHITE
	else:
		# No special version: tint the plain picture instead.
		self_modulate = TimeOfDay.tint()
