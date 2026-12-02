extends Node2D
## Attach this to the root node of every area (garden, street, park...).
##
## When the area loads, it looks for the spawn point that SceneChanger asked
## for and moves the witch there. Spawn points are Marker2D nodes inside a
## child node called "SpawnPoints". Name them after where you arrive from,
## e.g. "Left", "Right" or "ArenaDoor".

## The name shown in the corner of the screen (handy while building levels).
@export var area_name := "Area"

@onready var player: Node2D = $Player


func _ready() -> void:
	if has_node("AreaLabel"):
		$AreaLabel.text = area_name

	var spawn_name: String = SceneChanger.next_spawn
	if spawn_name == "":
		return # First area of the game: keep the witch where she was placed.

	var spawn := get_node_or_null("SpawnPoints/" + spawn_name)
	if spawn:
		player.global_position = spawn.global_position
		# Face away from the edge she came in from.
		if spawn_name == "Right":
			player.face(-1)
	else:
		push_warning("%s has no spawn point called '%s'" % [name, spawn_name])
