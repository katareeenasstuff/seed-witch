extends SceneTree
## Automatic check that the areas connect properly. You don't need this to play.
## Run from a terminal (in the project folder):
##     godot --headless -s tests/smoke_test.gd

var failures := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var changer = root.get_node("SceneChanger")

	change_scene_to_file("res://scenes/areas/garden.tscn")
	await _frames(5)
	_check(current_scene.name == "ApartmentGarden", "starts in the garden")

	# Hold "right" for a while: the witch should actually move.
	var start_x: float = _player().position.x
	Input.action_press("move_right")
	await _frames(30)
	Input.action_release("move_right")
	_check(_player().position.x > start_x + 10, "walking right moves the witch")
	_check(_player().is_on_floor(), "the witch stands on the ground")

	# Walk off the right edge -> street, arriving on its left side.
	await _walk_to_edge(330.0, changer)
	_check(current_scene.name == "CityStreet", "garden right edge leads to the street")
	_check(abs(_player().position.x - 16) < 2, "arrive at the street's Left spawn")

	# Door into the arena (needs the interact key).
	_player().position.x = 170
	await _frames(5)
	await _press_interact(changer)
	_check(current_scene.name == "BossArena", "street door leads to the arena")

	# And back out again.
	await _frames(5)
	await _press_interact(changer)
	_check(current_scene.name == "CityStreet", "arena door leads back to the street")
	_check(abs(_player().position.x - 170) < 2, "arrive at the street's ArenaDoor spawn")

	# Street right edge -> park, park left edge -> street.
	await _walk_to_edge(330.0, changer)
	_check(current_scene.name == "CityPark", "street right edge leads to the park")
	await _walk_to_edge(-10.0, changer)
	_check(current_scene.name == "CityStreet", "park left edge leads back to the street")
	_check(abs(_player().position.x - 304) < 2, "arrive at the street's Right spawn")

	print("\n%s (%d failed)" % ["ALL GOOD" if failures == 0 else "PROBLEMS FOUND", failures])
	quit(1 if failures > 0 else 0)


func _player() -> CharacterBody2D:
	return current_scene.get_node("Player")


func _frames(count: int) -> void:
	for i in count:
		await physics_frame


func _walk_to_edge(x: float, changer) -> void:
	_player().position.x = x
	await _frames(3)
	while changer.is_changing:
		await process_frame
	await _frames(3)


func _press_interact(changer) -> void:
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
