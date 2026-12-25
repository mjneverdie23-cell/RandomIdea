## Keyboard and mouse -> Intent, plus the player camera.
##
## The only file that reads gameplay input. It writes the same Intent a bot
## produces, so gameplay code stays input-agnostic (a gamepad or a network client
## would slot in right here).
##
## Sensitivity, field of view and key bindings come from the Settings autoload.
class_name PlayerController
extends Node

const PITCH_LIMIT := 1.52
const SPRINT_FOV_BONUS := 5.0
## Radians per mouse count at sensitivity 1.0.
const MOUSE_SCALE := 0.001

var character: Character
var camera: Camera3D
var view_model: ViewModel
## Set false while a menu owns the mouse.
var input_enabled: bool = true

var _free_camera: bool = false
var _spectate_target: Character
var _aim_toggled: bool = false
var _crouch_toggled: bool = false
var _shake: float = 0.0
## Eye position on the last two physics ticks. The camera slides between them, so
## movement stays smooth at any frame rate.
var _eye_previous := Vector3.ZERO
var _eye_current := Vector3.ZERO

func setup(p_character: Character) -> void:
	character = p_character
	camera = Camera3D.new()
	camera.name = "PlayerCamera"
	camera.fov = Settings.vertical_fov()
	camera.near = 0.02
	camera.far = 1200.0
	camera.current = true
	character.head.add_child(camera)
	camera.top_level = true
	_eye_previous = character.eye_position()
	_eye_current = _eye_previous

	view_model = ViewModel.new()
	view_model.name = "ViewModel"
	camera.add_child(view_model)

func _ready() -> void:
	set_process_unhandled_input(true)
	Events.grenade_exploded.connect(func(position): add_shake(position, 22.0, 0.7))
	Events.bomb_exploded.connect(func(position): add_shake(position, 120.0, 1.6))

func add_shake(position: Vector3, reach: float, strength: float) -> void:
	var distance := camera.global_position.distance_to(position)
	_shake = maxf(_shake, strength * clampf(1.0 - distance / reach, 0.0, 1.0))

func is_aiming() -> bool:
	var weapon := character.inventory.active_weapon()
	return character.intent.aim and weapon != null and weapon.data.ads_zoom > 1.0 and not weapon.reloading

func _unhandled_input(event: InputEvent) -> void:
	var motion := event as InputEventMouseMotion
	if motion == null or not input_enabled or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	var sensitivity: float = Settings.get_value(&"mouse_sensitivity") * MOUSE_SCALE
	if is_aiming():
		# Matching the zoom keeps a flick the same length on screen.
		var zoom := tan(deg_to_rad(camera.fov) * 0.5) / tan(deg_to_rad(Settings.vertical_fov()) * 0.5)
		sensitivity *= Settings.get_value(&"aim_sensitivity") * zoom
	character.intent.yaw -= motion.relative.x * sensitivity
	var direction := 1.0 if Settings.get_value(&"invert_y") else -1.0
	character.intent.pitch = clampf(character.intent.pitch + motion.relative.y * sensitivity * direction, -PITCH_LIMIT, PITCH_LIMIT)

func _physics_process(_delta: float) -> void:
	if character == null or not is_instance_valid(character):
		return
	_eye_previous = _eye_current
	_eye_current = character.eye_position()
	if _eye_previous.distance_to(_eye_current) > 2.0:
		_eye_previous = _eye_current  # respawned or teleported

func _process(delta: float) -> void:
	if character == null or not is_instance_valid(character):
		return
	# You see your own shadow, never your own body - until you are dead or overhead.
	character.visual.set_first_person(character.health.alive and not _free_camera)
	character.name_tag.visible = false
	_poll_actions()
	_update_camera(delta)
	if view_model != null:
		if _free_camera:
			view_model.visible = false
		else:
			view_model.update(delta, character)

func _poll_actions() -> void:
	var intent := character.intent
	if input_enabled and not character.health.alive and Input.is_action_just_pressed("fire"):
		_spectate_next()
	if not input_enabled or not character.health.alive:
		_release(intent)
		return

	intent.move_forward = Input.get_action_strength("move_forward") - Input.get_action_strength("move_backward")
	intent.move_right = Input.get_action_strength("move_right") - Input.get_action_strength("move_left")
	intent.jump = Input.is_action_pressed("jump")
	intent.sprint = Input.is_action_pressed("sprint")
	intent.use = Input.is_action_pressed("use")
	intent.fire = Input.is_action_pressed("fire")
	if Settings.get_value(&"toggle_aim"):
		_aim_toggled = _aim_toggled != Input.is_action_just_pressed("aim")
		intent.aim = _aim_toggled
	else:
		intent.aim = Input.is_action_pressed("aim")
	if Settings.get_value(&"toggle_crouch"):
		_crouch_toggled = _crouch_toggled != Input.is_action_just_pressed("crouch")
		intent.crouch = _crouch_toggled
	else:
		intent.crouch = Input.is_action_pressed("crouch")

	if Input.is_action_just_pressed("reload"):
		intent.reload = true
	if Input.is_action_just_pressed("throw_grenade"):
		intent.throw_grenade = true
	if Input.is_action_just_pressed("drop_bomb"):
		intent.drop = true
	if Input.is_action_just_pressed("ability_primary"):
		intent.use_ability = 0
	if Input.is_action_just_pressed("ability_secondary"):
		intent.use_ability = 1
	if Input.is_action_just_pressed("slot_primary"):
		_switch_to(GameEnums.WeaponSlot.PRIMARY)
	if Input.is_action_just_pressed("slot_secondary"):
		_switch_to(GameEnums.WeaponSlot.SECONDARY)
	if Input.is_action_just_pressed("slot_melee"):
		_switch_to(GameEnums.WeaponSlot.MELEE)
	if Input.is_action_just_pressed("toggle_freecam"):
		toggle_free_camera()

func _switch_to(slot: GameEnums.WeaponSlot) -> void:
	character.intent.switch_to_slot = slot
	_aim_toggled = false

func _release(intent: Intent) -> void:
	intent.move_forward = 0.0
	intent.move_right = 0.0
	intent.fire = false
	intent.aim = false
	intent.jump = false
	intent.use = false
	intent.sprint = false
	_aim_toggled = false

func _update_camera(delta: float) -> void:
	if camera == null or _free_camera:
		return
	_shake = maxf(0.0, _shake - delta * 1.8)

	if character.health.alive:
		_spectate_target = null
		camera.global_position = _eye_previous.lerp(_eye_current, Engine.get_physics_interpolation_fraction())
		# The camera carries the recoil, so the crosshair is always where bullets go.
		var weapon := character.inventory.active_weapon()
		var recoil := Vector2(weapon.recoil_pitch, weapon.recoil_yaw) if weapon != null else Vector2.ZERO
		var tremor := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _shake * _shake * 0.035
		camera.global_rotation = Vector3(
			character.pitch + deg_to_rad(recoil.x) + tremor.x,
			character.yaw + deg_to_rad(recoil.y) + tremor.y, 0.0)

		var base := Settings.vertical_fov()
		var target_fov := base
		if is_aiming():
			target_fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(base) * 0.5) / weapon.data.ads_zoom))
		elif character.intent.sprint and character.horizontal_speed() > 4.0:
			target_fov = base + SPRINT_FOV_BONUS
		camera.fov = lerpf(camera.fov, target_fov, minf(1.0, delta * 14.0))
		return

	# Dead: follow a living teammate, otherwise hover over the body.
	if spectated() == null:
		_spectate_next()
	var focus: Character = _spectate_target if _spectate_target != null else character
	camera.fov = Settings.vertical_fov()
	var pivot := focus.global_position + Vector3(0, 1.5, 0)
	var behind := pivot + Vector3(sin(focus.yaw) * 4.6, 1.5, cos(focus.yaw) * 4.6)
	# Never let a cliff come between the camera and its subject.
	var query := PhysicsRayQueryParameters3D.create(pivot, behind, Character.LAYER_WORLD)
	var hit := character.get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		behind = pivot.lerp(hit["position"], 0.9)
	camera.global_position = camera.global_position.lerp(behind, minf(1.0, delta * 5.0))
	if not camera.global_position.is_equal_approx(pivot):
		camera.look_at(pivot)

## The teammate being watched, or null while alive or alone.
func spectated() -> Character:
	if _spectate_target == null or not is_instance_valid(_spectate_target) or not _spectate_target.health.alive:
		return null
	return _spectate_target

func _spectate_next() -> void:
	var mates: Array = Game.session.characters.filter(func(c):
		return c != character and c.team_id == character.team_id and c.health.alive)
	_spectate_target = null
	if not mates.is_empty():
		var previous := mates.find(spectated())
		_spectate_target = mates[(previous + 1) % mates.size()]

## Overhead debug camera - useful for reading the map layout.
func toggle_free_camera() -> bool:
	_free_camera = not _free_camera
	if view_model != null:
		view_model.visible = not _free_camera
	# Distance fog would turn the whole map into haze from up there.
	var world_environment := get_tree().get_first_node_in_group("world_environment")
	if world_environment != null and world_environment.environment != null:
		world_environment.environment.fog_enabled = not _free_camera
	if _free_camera:
		var bounds: AABB = Game.session.compiled_map.bounds
		var span := maxf(bounds.size.x, bounds.size.z)
		camera.global_position = bounds.get_center() + Vector3(0, span * 1.15, 0.001)
		camera.look_at(bounds.get_center())
	return _free_camera

func set_input_enabled(enabled: bool) -> void:
	input_enabled = enabled
	if not enabled and character != null:
		_release(character.intent)
