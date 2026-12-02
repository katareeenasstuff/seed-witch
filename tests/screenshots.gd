extends SceneTree
## Saves a screenshot of every area at every time of day into screenshots/.
## Needs a real window (not --headless). From the project folder:
##     godot -s tests/screenshots.gd

const SHOTS := [
	# scene, file name, where to put the witch (or null), camera section for the garden
	["rooftop_garden", "rooftop_garden", null],
	["apartment", "apartment", Vector2(300, 300)],
	["street", "street", Vector2(292, 300)],
	["overgrown", "overgrown", Vector2(480, 224)],
	["alley", "alley_bottom", Vector2(200, 1040)],
	["alley", "alley_top", Vector2(120, 200)],
	["rooftops", "rooftops", Vector2(500, 224)],
	["factory", "factory", Vector2(300, 300)],
	["sewer", "sewer", Vector2(660, 236)],
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://screenshots"))
	var tod = root.get_node("TimeOfDay")
	for shot in SHOTS:
		var times := [0, 1, 2, 3] if shot[0] != "sewer" else [3]
		for t in times:
			tod.set_time(t)
			change_scene_to_file("res://scenes/areas/%s.tscn" % shot[0])
			await process_frame
			await process_frame
			var p = current_scene.get_tree().get_first_node_in_group("player")
			if shot[2] != null:
				p.global_position = shot[2]
				if p.has_node("Camera2D"):
					p.get_node("Camera2D").reset_smoothing()
			for i in 12:
				await process_frame
			var img := root.get_texture().get_image()
			var suffix: String = "" if shot[0] == "sewer" else "_" + tod.NAMES[t]
			img.save_png("res://screenshots/%s%s.png" % [shot[1], suffix])
	# a few extra garden sections, at midday
	tod.set_time(1)
	change_scene_to_file("res://scenes/areas/rooftop_garden.tscn")
	await process_frame
	await process_frame
	var garden = current_scene
	for s in [Vector2i(1, 1), Vector2i(3, 0), Vector2i(2, 2), Vector2i(3, 3), Vector2i(0, 3)]:
		var player = garden.player
		player.global_position = garden.section_center(s) + Vector2(0, 40)
		for i in 50:
			await process_frame
		root.get_texture().get_image().save_png("res://screenshots/rooftop_garden_section_%d_%d.png" % [s.x, s.y])
	quit()
