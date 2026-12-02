extends "res://scripts/area.gd"
## The big isometric rooftop garden.
##
## The garden is split into "sections" of 10 x 10 tiles. Each section is a
## diamond that fills one screen. When the witch walks over the edge of a
## section (towards a corner of the screen), the camera slides over to the
## next section, like turning a page.
##
## To make the garden bigger: paint more tiles in the Ground layer, move the
## roof edges, and raise sections_x / sections_y.

## Tiles per section, along each side of the diamond.
@export var section_tiles := 10
## How many sections the garden has in each direction.
@export var sections_x := 4
@export var sections_y := 4
## How long the camera takes to slide to the next section (seconds).
@export var slide_time := 0.45

@onready var ground: TileMapLayer = $World/Ground
@onready var camera: Camera2D = $Camera2D
@onready var backdrop: Node2D = $Backdrop/Holder

var section := Vector2i(-1, -1)
var _tween: Tween


func _ready() -> void:
	super._ready()
	_update_section(true)


func _physics_process(_delta: float) -> void:
	_update_section(false)


## Which section a scene position is in.
func section_at(pos: Vector2) -> Vector2i:
	var tile := ground.local_to_map(ground.to_local(pos))
	return Vector2i(
		clampi(floori(float(tile.x) / section_tiles), 0, sections_x - 1),
		clampi(floori(float(tile.y) / section_tiles), 0, sections_y - 1))


## The middle of a section's diamond, in scene coordinates.
func section_center(s: Vector2i) -> Vector2:
	var first := ground.map_to_local(s * section_tiles)
	var last := ground.map_to_local(s * section_tiles + Vector2i(section_tiles - 1, section_tiles - 1))
	return ground.to_global((first + last) / 2.0)


func _update_section(instant: bool) -> void:
	if player == null:
		return
	var s := section_at(player.global_position)
	if s == section:
		return
	section = s
	var target := section_center(s)
	if _tween:
		_tween.kill()
	if instant:
		camera.global_position = target
	else:
		_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		_tween.tween_property(camera, "global_position", target, slide_time)


func _process(_delta: float) -> void:
	# The city in the background drifts a little as the camera moves,
	# which makes it feel far away.
	backdrop.position = -camera.global_position * 0.04
