## The visual half of a character.
##
## Owns whatever CharacterModels produced and mirrors simulation state onto it.
## It reads the character; it never writes to it - all state lives in the
## simulation, which is what keeps the renderer replaceable.
class_name CharacterVisual
extends Node3D

var model: Node3D
var _was_alive: bool = true
var _first_person: bool = false

func apply_class(class_data: CharacterClassData, team_color: Color) -> void:
	if model != null:
		model.queue_free()
	model = CharacterModels.create(class_data, team_color)
	add_child(model)
	_was_alive = true
	if _first_person:
		_apply_first_person()

func set_team_color(color: Color) -> void:
	if model != null and model.has_method("set_team_color"):
		model.set_team_color(color)

## The local player casts a shadow but cannot see their own body.
func set_first_person(enabled: bool) -> void:
	if enabled != _first_person:
		_first_person = enabled
		_apply_first_person()

func _apply_first_person() -> void:
	if model == null:
		return
	if model.has_method("set_shadow_only"):
		model.set_shadow_only(_first_person)
	else:
		model.visible = not _first_person

## Where shots appear to leave this character's weapon.
func muzzle_position(character) -> Vector3:
	if model != null and model.has_method("muzzle_global"):
		return model.muzzle_global()
	return character.eye_position() + character.look_direction() * 0.6

## Called every frame by Character with its current state.
func sync(character) -> void:
	if model == null:
		return
	var alive: bool = character.health.alive
	if alive != _was_alive:
		if model.has_method("play_animation"):
			model.play_animation(&"death" if not alive else &"idle")
		_was_alive = alive
	if model.has_method("set_pose"):
		model.set_pose({
			"yaw": character.yaw,
			"pitch": character.pitch,
			"velocity": character.velocity,
			"speed": Vector2(character.velocity.x, character.velocity.z).length(),
			"crouching": character.is_crouching,
			"airborne": not character.is_on_floor(),
			"aiming": character.intent.aim,
			"sprinting": character.intent.sprint and not character.intent.fire,
			"weapon": character.inventory.active_weapon(),
			"has_bomb": character.inventory.has_bomb,
			"delta": character.get_physics_process_delta_time(),
		})
	if model.has_method("set_opacity"):
		model.set_opacity(0.08 if character.effects.is_invisible() else 1.0)
