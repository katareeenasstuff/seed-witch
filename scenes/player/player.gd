extends CharacterBody2D
## The little witch you control.
##
## Tweak the numbers below in the Inspector (click the Player node) to change
## how she feels to move. Distances are in game pixels.

@export var walk_speed := 170.0
@export var jump_velocity := -470.0
@export var gravity := 1400.0

@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D


func _ready() -> void:
	# Exits and doors look for this group to know the player touched them.
	add_to_group("player")


func _physics_process(delta: float) -> void:
	# Fall when not standing on something.
	if not is_on_floor():
		velocity.y += gravity * delta

	# Jump.
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity

	# Walk: -1 = left, 0 = standing still, 1 = right.
	var direction := Input.get_axis("move_left", "move_right")
	velocity.x = direction * walk_speed

	move_and_slide()
	_update_animation(direction)


func _update_animation(direction: float) -> void:
	if direction != 0:
		face(direction)
		sprite.play("walk")
	else:
		sprite.play("idle")


## Turn to look left (negative) or right (positive).
func face(direction: float) -> void:
	# The placeholder art faces right, so flip it when looking left.
	sprite.flip_h = direction < 0
