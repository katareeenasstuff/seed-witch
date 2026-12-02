extends SceneTree
## Automatic check that the areas connect properly. You don't need this to play.
## Run from a terminal (in the project folder):
##     godot --headless -s tests/smoke_test.gd

var failures := 0
var changer


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	changer = root.get_node("SceneChanger")
	var tod = root.get_node("TimeOfDay")

	# --- rooftop garden (isometric) ---
	change_scene_to_file("res://scenes/areas/rooftop_garden.tscn")
	await _frames(5)
	_check(current_scene.name == "RooftopGarden", "starts in the rooftop garden")
	var garden = current_scene
	_check(garden.section == Vector2i(0, 0), "camera starts on the first section")

	var start: Vector2 = _player().position
	Input.action_press("move_down")
	await _frames(30)
	Input.action_release("move_down")
	_check(_player().position.y > start.y + 10, "walking down moves the witch in the garden")

	# Put her inside another section: the camera should slide there.
	_player().global_position = garden.section_center(Vector2i(2, 1))
	await _frames(60)
	_check(garden.section == Vector2i(2, 1), "garden switches to the section the witch walks into")
	_check(garden.camera.global_position.distance_to(garden.section_center(Vector2i(2, 1))) < 2,
		"camera slid to the new section")

	# The roof edge stops her walking off the building.
	_player().global_position = garden.section_center(Vector2i(3, 3))
	await _frames(5)
	Input.action_press("move_down")
	await _frames(120)
	Input.action_release("move_down")
	_check(_player().global_position.y < 1280, "roof edge stops the witch")

	# Time of day: the tint and backdrop change.
	tod.set_time(tod.NIGHT)
	await _frames(2)
	_check(garden.get_node("World").modulate == tod.TINTS[tod.NIGHT], "night tints the garden")
	_check(garden.get_node("Backdrop/Holder/Sky").texture.resource_path.ends_with("backdrop_night.png"),
		"night swaps the sky picture")
	tod.set_time(tod.MORNING)

	# Stairwell door -> apartment.
	_player().global_position = garden.get_node("SpawnPoints/Door").global_position
	await _frames(3)
	await _press_interact()
	_check(current_scene.name == "Apartment", "garden door leads down to the apartment")

	# --- side-scrolling areas ---
	_player().global_position = Vector2(48, 300)
	await _frames(3)
	await _press_interact()
	_check(current_scene.name == "CityStreet", "apartment front door leads to the street")
	_check(_near(_player(), Vector2(292, 300)), "arrive at the street's apartment door")

	_player().global_position = Vector2(602, 300)
	await _frames(3)
	await _press_interact()
	_check(current_scene.name == "BossArena", "street door leads to the arena")
	await _frames(5)
	await _press_interact()
	_check(current_scene.name == "CityStreet", "arena door leads back to the street")

	_player().global_position = Vector2(1040, 300)
	await _frames(3)
	await _press_interact()
	_check(current_scene.name == "MushroomSewer", "manhole leads down to the sewer")
	await _frames(3)
	await _press_interact()
	_check(current_scene.name == "CityStreet", "sewer ladder leads back up")

	await _walk_to(Vector2(-20, 300))
	_check(current_scene.name == "OvergrownLane", "street left edge leads to the overgrown lane")
	await _walk_to(Vector2(980, 300))
	_check(current_scene.name == "CityStreet", "overgrown lane leads back to the street")

	await _walk_to(Vector2(1300, 300))
	_check(current_scene.name == "FireEscapeAlley", "street right edge leads to the alley")

	# Climb the first flight of stairs by walking right.
	Input.action_press("move_right")
	await _frames(150)
	Input.action_release("move_right")
	_check(_player().position.y < 940 and _player().is_on_floor(), "the witch can walk up the fire escape")

	await _walk_to(Vector2(-20, 180))
	_check(current_scene.name == "Rooftops", "alley top leads to the rooftops")
	await _walk_to(Vector2(-20, 240))
	_check(current_scene.name == "FireEscapeAlley", "rooftops lead back to the alley")
	await _walk_to(Vector2(660, 1020))
	_check(current_scene.name == "FactoryEdge", "alley right edge leads to the factory")

	print("\n%s (%d failed)" % ["ALL GOOD" if failures == 0 else "PROBLEMS FOUND", failures])
	quit(1 if failures > 0 else 0)


func _player() -> Node2D:
	return get_first_node_in_group("player")


func _near(node: Node2D, pos: Vector2) -> bool:
	return node.global_position.distance_to(pos) < 3


func _frames(count: int) -> void:
	for i in count:
		await physics_frame


func _walk_to(pos: Vector2) -> void:
	_player().global_position = pos
	await _frames(3)
	while changer.is_changing:
		await process_frame
	await _frames(3)


func _press_interact() -> void:
	Input.action_press("interact")
	await process_frame
	await process_frame
	Input.action_release("interact")
	await _frames(3)
	while changer.is_changing:
		await process_frame
	await _frames(3)


func _check(ok: bool, what: String) -> void:
	print(("  ok    " if ok else "  FAIL  ") + what)
	if not ok:
		failures += 1
