extends Node
## TimeOfDay remembers whether it is morning, midday, evening or night.
##
## It is an autoload (always there, like SceneChanger), so any script can ask:
##
##     if TimeOfDay.current == TimeOfDay.NIGHT: ...
##
## and anything that should change with the time listens to the signal:
##
##     TimeOfDay.time_changed.connect(_on_time_changed)
##
## Press T in the game to jump to the next time of day (handy for testing).

signal time_changed(new_time: int)

enum { MORNING, MIDDAY, EVENING, NIGHT }

## Names used for labels and for picking art files (sky_morning.png, ...).
const NAMES := ["morning", "midday", "evening", "night"]

## Colour that characters and props are tinted with at each time of day.
## White = no change. Change these to make nights darker, evenings pinker...
const TINTS := [
	Color(1.0, 0.94, 0.88), # morning: soft warm light
	Color(1.0, 1.0, 1.0), # midday: plain daylight
	Color(1.0, 0.76, 0.70), # evening: orange sunset
	Color(0.42, 0.46, 0.70), # night: dim and blue
]

## How brightly lamps and lit windows glow (0 = off, 1 = full).
const GLOW := [0.0, 0.0, 0.7, 1.0]

## Seconds each time of day lasts before moving on by itself.
## 0 means the time only changes when you press T (or call next()).
@export var seconds_per_phase := 0.0

var current := MORNING
var _timer := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(delta: float) -> void:
	if seconds_per_phase > 0.0:
		_timer += delta
		if _timer >= seconds_per_phase:
			_timer = 0.0
			next()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("next_time"):
		next()


## Go to the following time of day (night wraps back round to morning).
func next() -> void:
	set_time((current + 1) % 4)


func set_time(new_time: int) -> void:
	current = new_time
	time_changed.emit(current)


func time_name() -> String:
	return NAMES[current]


func tint() -> Color:
	return TINTS[current]


func glow() -> float:
	return GLOW[current]
