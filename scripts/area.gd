extends Node2D
## Attach this to the root node of every area (street, sewer, rooftops...).
##
## When the area loads, it looks for the spawn point that SceneChanger asked
## for and moves the witch there. Spawn points are Marker2D nodes inside a
## child node called "SpawnPoints". Name them after where you arrive from,
## e.g. "Left", "Right" or "ArenaDoor".
##
## It also tells the witch's camera how big the area is, so the camera
## follows her but never shows anything outside the area.

## The name shown in the corner of the screen (handy while building levels).
@export var area_name := "Area"
## Size of the area in pixels. 640 x 360 = exactly one screen (no scrolling).
@export var area_size := Vector2(640, 360)

var player: Node2D


func _ready() -> void:
	# The witch puts herself in the "player" group, so we can find her
	# wherever she is in the scene tree.
	player = get_tree().get_first_node_in_group("player")

	if has_node("AreaLabel"):
		$AreaLabel.text = area_name
	if has_node("HUD"):
		$HUD.set_area_name(area_name)

	var spawn_name: String = SceneChanger.next_spawn
	if spawn_name != "" and player:
		var spawn := get_node_or_null("SpawnPoints/" + spawn_name)
		if spawn:
			player.global_position = spawn.global_position
			# Face away from the edge she came in from.
			if spawn_name == "Right":
				player.face(-1)
		else:
			push_warning("%s has no spawn point called '%s'" % [name, spawn_name])

	_setup_camera()


func _setup_camera() -> void:
	if player == null or not player.has_node("Camera2D"):
		return
	var cam: Camera2D = player.get_node("Camera2D")
	cam.limit_left = 0
	cam.limit_top = 0
	cam.limit_right = int(area_size.x)
	cam.limit_bottom = int(area_size.y)
	cam.make_current()
	# Jump straight to the witch instead of gliding in from somewhere else.
	cam.reset_smoothing()
