extends Area2D
## A zone that sends the witch to another area.
##
## Use it in two ways:
##  * Screen edge: put it just outside the left/right edge of the screen and
##    leave "needs_interact" OFF. Walking into it changes the area.
##  * Door: put it on top of a door and turn "needs_interact" ON. The witch
##    has to stand in it and press the interact key (E / W / Up).

## The scene to load. Click the folder icon in the Inspector to pick one.
@export_file("*.tscn") var target_scene := ""
## The spawn point (Marker2D in the target's SpawnPoints) to arrive at.
@export var target_spawn := ""
## Door mode: wait for the interact key instead of triggering on touch.
@export var needs_interact := false

var _player_inside := false


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	_show_prompt(false)


func _process(_delta: float) -> void:
	if needs_interact and _player_inside and Input.is_action_just_pressed("interact"):
		_go()


func _on_body_entered(body: Node2D) -> void:
	if not body.is_in_group("player"):
		return
	_player_inside = true
	if needs_interact:
		_show_prompt(true)
	else:
		_go()


func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		_player_inside = false
		_show_prompt(false)


func _go() -> void:
	if target_scene == "":
		push_warning("%s has no target_scene set" % name)
		return
	# call_deferred = "do it right after physics finishes this frame".
	# Changing scenes in the middle of a physics callback upsets Godot.
	SceneChanger.go_to.call_deferred(target_scene, target_spawn)


## If the exit has a child called "Prompt" (e.g. a Label saying "E"),
## show it only while the witch can use the door.
func _show_prompt(visible_now: bool) -> void:
	if has_node("Prompt"):
		$Prompt.visible = visible_now
