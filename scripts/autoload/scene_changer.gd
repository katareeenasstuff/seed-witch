extends CanvasLayer
## SceneChanger moves the witch from one area (scene) to another.
##
## It is an "autoload", which means Godot creates it once when the game starts
## and it stays alive while scenes come and go. Any script can call it:
##
##     SceneChanger.go_to("res://scenes/areas/street.tscn", "Left")
##
## The second argument is the name of a spawn point (a Marker2D inside the
## new area's "SpawnPoints" node) where the witch should appear.

## How long the fade to black (and back) takes, in seconds.
const FADE_TIME := 0.2

## Name of the spawn point the next area should use. Areas read this in _ready().
var next_spawn := ""

## True while we are in the middle of switching. Stops double triggers.
var is_changing := false

var _fade_rect: ColorRect


func _ready() -> void:
	# Keep running even if the game is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Draw above everything else.
	layer = 100

	# A black rectangle covering the whole screen, invisible to start with.
	_fade_rect = ColorRect.new()
	_fade_rect.color = Color.BLACK
	_fade_rect.modulate.a = 0.0
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_fade_rect)


## Fade out, load the new area, put the witch at spawn_name, fade back in.
func go_to(scene_path: String, spawn_name: String) -> void:
	if is_changing:
		return
	is_changing = true
	next_spawn = spawn_name

	await _fade(1.0)
	get_tree().change_scene_to_file(scene_path)
	# Wait one frame so the new scene is fully set up before we fade back in.
	await get_tree().process_frame
	await _fade(0.0)

	is_changing = false


func _fade(target_alpha: float) -> void:
	var tween := create_tween()
	tween.tween_property(_fade_rect, "modulate:a", target_alpha, FADE_TIME)
	await tween.finished
