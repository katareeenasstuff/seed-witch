extends CharacterBody2D
## The witch in the rooftop garden, seen from above at an angle (isometric).
##
## Unlike the side-scrolling witch she has no gravity or jump: she walks in
## eight directions. Up/down movement is squashed to half speed on screen,
## because in this view the ground is drawn squashed to half height
## (the tiles are 64 wide but only 32 tall). That makes diagonal walking
## follow the lines of the tiles exactly.

@export var walk_speed := 150.0

@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D


func _ready() -> void:
	add_to_group("player")


func _physics_process(_delta: float) -> void:
	var input := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	# Squash the up/down part so diagonals run along the tile edges.
	var dir := Vector2(input.x, input.y * 0.5)
	if dir.length() > 0.0:
		dir = dir.normalized()
	velocity = dir * walk_speed
	move_and_slide()

	if input != Vector2.ZERO:
		if input.x != 0.0:
			face(input.x)
		sprite.play("walk")
	else:
		sprite.play("idle")


## Turn to look left (negative) or right (positive).
func face(direction: float) -> void:
	sprite.flip_h = direction < 0
