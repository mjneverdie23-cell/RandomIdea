## Poses a rigged dinosaur from simulation state.
##
## There are no baked animations. Every tick the legs are solved from how far the
## body actually moved (so feet do not skate), the spine follows the aim, and both
## hands are solved onto whatever weapon is being carried - which is why any gun works
## with any dinosaur without new animation.
##
## A GLB needs these bones, in this hierarchy, facing -Z:
##   hips > chest > neck > head > jaw
##   hips > tail1 > tail2 > tail3
##   hips > thigh/shin/foot   L and R
##   chest > arm/fore/hand    L and R
class_name DinosaurModel
extends Node3D

const MODEL_DIR := "res://assets/models/characters"
const PARENTS := {
	"hips": "", "chest": "hips", "neck": "chest", "head": "neck", "jaw": "head",
	"tail1": "hips", "tail2": "tail1", "tail3": "tail2",
	"thighL": "hips", "shinL": "thighL", "footL": "shinL",
	"thighR": "hips", "shinR": "thighR", "footR": "shinR",
	"armL": "chest", "foreL": "armL", "handL": "foreL",
	"armR": "chest", "foreR": "armR", "handR": "foreR",
}
const DEATH_SECONDS := 0.55

static var _hides: Dictionary = {}

var _skeleton: Skeleton3D
var _tilt := Node3D.new()        ## topples over on death
var _height: float = 1.85
var _index: Dictionary = {}
var _rest: Dictionary = {}       ## bone -> rest transform in model space
var _offset: Dictionary = {}     ## bone -> rest origin in its parent's space
var _pose: Dictionary = {}       ## bone -> this tick's transform in model space
var _ball: Dictionary = {}       ## "L"/"R" -> resting contact point of the foot
var _meshes: Array[MeshInstance3D] = []
var _notifier: VisibleOnScreenNotifier3D
var _weapon: Weapon
var _weapon_model: WeaponModel
var _bomb: Node3D

var _phase: float = 0.0
var _clock: float = randf() * 10.0
var _crouch: float = 0.0
var _air: float = 0.0
var _run: float = 0.0
var _speed: float = 0.0
var _dead: float = 0.0
var _is_dead: bool = false
var _fall_side: float = 1.0
var _last_yaw: float = 0.0
var _turn: float = 0.0
var _swing: int = 0
var _last_since: float = 1000.0
var _shadow_only: bool = false
## Keep posing while off screen (menus and tools render through other cameras).
var always_pose: bool = false

# ----------------------------------------------------------------- creation --
static func path_for(model_key: StringName) -> String:
	return "%s/%s.glb" % [MODEL_DIR, model_key]

static func exists(model_key: StringName) -> bool:
	return ResourceLoader.exists(path_for(model_key))

static func create(class_data: CharacterClassData, team_color: Color) -> DinosaurModel:
	var model := DinosaurModel.new()
	model.name = "Dinosaur"
	model._height = class_data.hitbox_height
	var art: Node3D = (load(path_for(class_data.model_key)) as PackedScene).instantiate()
	dress(art, class_data, team_color)
	model.add_child(model._tilt)
	model._tilt.add_child(art)
	model._bind(art)
	return model

## Gives a dinosaur GLB its class hide, its team colour and the shared gear materials.
static func dress(root: Node, class_data: CharacterClassData, team_color: Color) -> void:
	for mesh_instance: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh_instance.mesh.get_surface_count():
			var imported := mesh_instance.mesh.surface_get_material(surface)
			var material_name := imported.resource_name if imported != null else ""
			var material: Material
			match material_name:
				"hide", "membrane": material = _hide(class_data, material_name == "membrane")
				"team_cloth": material = _cloth(team_color)
				_: material = MaterialLibrary.resolve(imported)
			if material != null:
				mesh_instance.set_surface_override_material(surface, material)

static func _hide(class_data: CharacterClassData, membrane: bool) -> Material:
	var key := "%s%s" % [class_data.id, membrane]
	if not _hides.has(key):
		var back := class_data.hide_color.lerp(class_data.accent_color, 0.35) if membrane else class_data.hide_color
		_hides[key] = MaterialLibrary.shader_material("dinosaur", {
			"albedo_map": "scales_albedo", "normal_map": "scales_normal", "orm_map": "scales_orm", "noise_map": "noise",
		}, {
			"back_color": back, "belly_color": back if membrane else class_data.belly_color,
			"accent_color": class_data.accent_color, "stripes": 0.0 if membrane else class_data.stripes,
		})
		if membrane:
			(_hides[key] as ShaderMaterial).shader = _two_sided((_hides[key] as ShaderMaterial).shader)
	return _hides[key]

static func _two_sided(shader: Shader) -> Shader:
	var copy := Shader.new()
	copy.code = shader.code.replace("shader_type spatial;", "shader_type spatial;\nrender_mode cull_disabled;")
	return copy

static func _cloth(team_color: Color) -> Material:
	var key := "cloth%s" % team_color.to_html()
	if not _hides.has(key):
		var cloth := MaterialLibrary.get_material(&"webbing").duplicate() as StandardMaterial3D
		cloth.albedo_color = Color(team_color.r, team_color.g, team_color.b) * 1.35
		cloth.albedo_color.a = 1.0
		# A breath of self-light keeps teams readable in deep shade.
		cloth.emission_enabled = true
		cloth.emission = team_color
		cloth.emission_energy_multiplier = 0.10
		_hides[key] = cloth
	return _hides[key]

func _bind(art: Node3D) -> void:
	_skeleton = art.find_children("*", "Skeleton3D", true, false)[0]
	for bone in PARENTS:
		var index := _skeleton.find_bone(bone)
		if index < 0:
			push_error("DinosaurModel: %s has no bone '%s'" % [art.name, bone])
			continue
		_index[bone] = index
		var rest := _skeleton.get_bone_global_rest(index)
		_rest[bone] = Transform3D(rest.basis.orthonormalized(), rest.origin)
		var parent: String = PARENTS[bone]
		_offset[bone] = _rest[parent].affine_inverse() * rest.origin if parent != "" else rest.origin
	for side in ["L", "R"]:
		var ankle: Vector3 = _rest["foot" + side].origin
		_ball[side] = Vector3(ankle.x, 0.03 * _height, ankle.z - 0.16 * _height / 1.85)
	for mesh: MeshInstance3D in art.find_children("*", "MeshInstance3D", true, false):
		_meshes.append(mesh)
	_notifier = VisibleOnScreenNotifier3D.new()
	_notifier.aabb = AABB(Vector3(-1.2, -0.2, -1.2), Vector3(2.4, 2.8, 2.4))
	add_child(_notifier)

# ---------------------------------------------------------- model interface --
func set_team_color(color: Color) -> void:
	for mesh in _meshes:
		for surface in mesh.mesh.get_surface_count():
			var imported := mesh.mesh.surface_get_material(surface)
			if imported != null and imported.resource_name == "team_cloth":
				mesh.set_surface_override_material(surface, _cloth(color))

func set_opacity(value: float) -> void:
	for mesh in _meshes:
		mesh.transparency = 1.0 - value
	if _weapon_model != null:
		_weapon_model.visible = value > 0.5 and not _is_dead
	if _bomb != null:
		_bomb.visible = _bomb.visible and value > 0.5

func set_shadow_only(enabled: bool) -> void:
	_shadow_only = enabled
	for mesh: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if enabled \
			else GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func play_animation(animation: StringName) -> void:
	_is_dead = animation == &"death"
	if _is_dead:
		_fall_side = 1.0 if randf() < 0.5 else -1.0
	else:
		_dead = 0.0
		_tilt.transform = Transform3D.IDENTITY

func muzzle_global() -> Vector3:
	if _weapon_model != null and WeaponModel.has_art(_weapon_model.data):
		return _weapon_model.muzzle_global()
	return global_transform * Vector3(0, _height * 0.72, -0.6)

func set_pose(state: Dictionary) -> void:
	var delta: float = state.get("delta", 1.0 / 60.0)
	var yaw: float = state.get("yaw", 0.0)
	_set_weapon(state.get("weapon"))
	_set_bomb(state.get("has_bomb", false))
	rotation.y = yaw
	if _is_dead:
		_topple(delta)
	elif not always_pose and not _shadow_only and not _notifier.is_on_screen():
		return  # nobody can see it; the next visible tick recomputes everything
	_clock += delta
	var follow := minf(1.0, delta * 10.0)
	var velocity: Vector3 = state.get("velocity", Vector3.ZERO)
	var local := Vector3(velocity.x, 0, velocity.z).rotated(Vector3.UP, -yaw)
	_speed = lerpf(_speed, local.length(), follow)
	_turn = lerpf(_turn, clampf(wrapf(yaw - _last_yaw, -PI, PI) / maxf(delta, 0.001), -4.0, 4.0), follow * 0.5)
	_last_yaw = yaw
	_crouch = lerpf(_crouch, float(state.get("crouching", false)), follow)
	_air = lerpf(_air, float(state.get("airborne", false)), follow)
	_run = lerpf(_run, float(state.get("sprinting", false) and _speed > 4.0), follow)
	_phase += _speed * delta / (1.05 + 0.30 * _speed)
	_solve(state.get("pitch", 0.0) * (1.0 - _dead), local.normalized() if _speed > 0.15 else Vector3.FORWARD)

# ------------------------------------------------------------------ solving --
func _solve(pitch: float, direction: Vector3) -> void:
	var scale_factor := _height / 1.85
	var pace := clampf(_speed / 6.0, 0.0, 1.0) * (1.0 - _air)
	var stride := sin(_phase * TAU)

	# Hips: bob twice per cycle, sink into a crouch, lean into the run.
	var hips: Vector3 = _rest["hips"].origin
	hips.y += absf(cos(_phase * TAU)) * 0.055 * pace - 0.03 * pace - _crouch * 0.215 * _height + sin(_clock * 1.7) * 0.006
	hips.z += _crouch * 0.05
	var lean := Basis(Vector3.RIGHT, -(0.13 * pace + 0.12 * _run + 0.30 * _crouch) * -direction.z) \
		* Basis(Vector3.BACK, -0.10 * pace * direction.x) * Basis(Vector3.UP, stride * 0.10 * pace)
	_rotate_bone("hips", lean, hips)
	var chest := Basis(Vector3.RIGHT, pitch * 0.45 - 0.05 * _run - 0.16 * _crouch) * Basis(Vector3.UP, -stride * 0.09 * pace) \
		* Basis(Vector3.RIGHT, -0.03 * sin(_clock * 1.7))
	_rotate_bone("chest", chest)
	_rotate_bone("neck", Basis(Vector3.RIGHT, pitch * 0.72 + 0.10 * _crouch))
	_rotate_bone("head", Basis(Vector3.RIGHT, pitch * 0.92) * Basis(Vector3.UP, clampf(_turn * 0.06, -0.2, 0.2)))
	_rotate_bone("jaw", Basis(Vector3.RIGHT, pitch * 0.92 - 0.05 - 0.03 * sin(_clock * 1.7) - 0.14 * pace - 0.35 * _dead))

	# Tail: counterweight that lags behind every turn.
	for i in 3:
		var bone := "tail%d" % (i + 1)
		var wave := sin(_clock * 1.3 - i * 0.8) * 0.06 + sin(_phase * TAU - i * 0.9) * 0.16 * pace
		_rotate_bone(bone, Basis(Vector3.UP, (wave - _turn * 0.05) * (i + 1)) * Basis(Vector3.RIGHT, 0.10 * pace * (i + 1) - 0.12 * _crouch + 0.16 * _air * (i + 1)))

	_solve_leg("L", 0.0, pace, direction, scale_factor)
	_solve_leg("R", 0.5, pace, direction, scale_factor)
	_solve_arms(pitch, stride * pace, scale_factor)
	_commit()

func _solve_leg(side: String, offset: float, pace: float, direction: Vector3, scale_factor: float) -> void:
	var p := fposmod(_phase + offset, 1.0)
	var reach := 0.40 * scale_factor * pace
	var along := lerpf(reach, -reach, p * 2.0) if p < 0.5 else lerpf(-reach, reach, smoothstep(0.0, 1.0, p * 2.0 - 1.0))
	var lift := 0.0 if p < 0.5 else sin((p * 2.0 - 1.0) * PI)
	var ball: Vector3 = _ball[side] + direction * along
	ball.y += lift * 0.24 * scale_factor * pace
	ball += Vector3(0, 0.30, 0.16 if side == "L" else -0.10) * _air * scale_factor
	ball.x += signf(ball.x) * 0.05 * _crouch

	# Heel rises through the swing and as the foot rolls off the ground.
	var roll := lift * 0.85 * pace + (0.55 * pace * smoothstep(0.32, 0.5, p) if p < 0.5 else 0.0) + 0.7 * _air + 0.25 * _crouch
	var heel: Vector3 = Basis(Vector3.RIGHT, -roll) * (_rest["foot" + side].origin - _ball[side])
	var ankle := ball + heel
	var hip := _origin("thigh" + side)
	var knee := _bend(hip, ankle, _length("thigh" + side, "shin" + side), _length("shin" + side, "foot" + side), Vector3(0, 0.1, -1))
	_aim("thigh" + side, "shin" + side, knee)
	_aim("shin" + side, "foot" + side, ankle)
	_rotate_bone("foot" + side, Basis(Vector3.RIGHT, -roll))

func _solve_arms(pitch: float, stride: float, scale_factor: float) -> void:
	var shoulder := (_origin("armL") + _origin("armR")) * 0.5
	var aim := Basis(Vector3.RIGHT, pitch)
	var right_wrist: Vector3
	var left_wrist: Vector3
	var hands := aim
	var armed := _weapon_model != null and not _weapon.is_melee_weapon()
	if armed:
		var data := _weapon.data
		var short := data.category == GameEnums.WeaponCategory.PISTOL
		var since := _weapon.time_since_last_shot
		var kick := maxf(0.0, 1.0 - since / 0.12) * clampf(0.02 + data.recoil_vertical * 0.02, 0.02, 0.07)
		var hold := Vector3(0.035, 0.015, -0.44) if short else Vector3(0.105, -0.035, -0.285)
		# Sprinting swings the muzzle down across the body.
		aim = aim * Basis(Vector3.UP, 0.75 * _run * (0.3 if short else 1.0)) * Basis(Vector3.RIGHT, -0.45 * _run)
		if _weapon.reloading:
			aim = aim * Basis(Vector3.RIGHT, 0.25) * Basis(Vector3.BACK, 0.35)
		var place := shoulder + Basis(Vector3.RIGHT, pitch) * (hold * scale_factor) + aim * Vector3(stride * 0.012, 0, kick)
		_weapon_model.transform = Transform3D(aim, place)
		_weapon_model.animate(_weapon)
		var support := _weapon_model.marker("foregrip")
		if _weapon.reloading:
			var t := _weapon.reload_fraction()
			support = support.lerp(_weapon_model.magazine_position(), sin(PI * clampf(t * 1.15, 0.0, 1.0)))
		right_wrist = place + aim * Vector3(0.015, -0.055, 0.075)
		left_wrist = place + aim * (support + Vector3(-0.015, -0.055, 0.060))
		hands = aim
	else:
		var since := _weapon.time_since_last_shot if _weapon != null else 1000.0
		if since < _last_since:
			_swing += 1
		_last_since = since
		var slash := sin(PI * clampf(since / 0.32, 0.0, 1.0)) if since < 0.32 else 0.0
		var lead_right := _swing % 2 == 0
		right_wrist = shoulder + aim * (Vector3(0.24, -0.16 + stride * 0.06, -0.30).lerp(Vector3(-0.12, -0.02, -0.55), slash if lead_right else 0.0) * scale_factor)
		left_wrist = shoulder + aim * (Vector3(-0.24, -0.16 - stride * 0.06, -0.30).lerp(Vector3(0.12, -0.02, -0.55), 0.0 if lead_right else slash) * scale_factor)
	if _dead > 0.0:
		right_wrist = right_wrist.lerp(shoulder + Vector3(0.34, -0.38, -0.20), _dead)
		left_wrist = left_wrist.lerp(shoulder + Vector3(-0.30, -0.30, -0.34), _dead)
	for side in ["L", "R"]:
		var wrist := right_wrist if side == "R" else left_wrist
		var out := 1.0 if side == "R" else -1.0
		var elbow := _bend(_origin("arm" + side), wrist, _length("arm" + side, "fore" + side), _length("fore" + side, "hand" + side), Vector3(out * 0.75, -1.0, 0.25))
		_aim("arm" + side, "fore" + side, elbow)
		_aim("fore" + side, "hand" + side, wrist)
		_rotate_bone("hand" + side, hands * Basis(Vector3.BACK, 0.0 if side == "R" else 0.9))

## Middle joint of a two-bone chain reaching from `from` to `to`, bending towards `pole`.
func _bend(from: Vector3, to: Vector3, upper: float, lower: float, pole: Vector3) -> Vector3:
	var reach := to - from
	var distance := clampf(reach.length(), absf(upper - lower) + 0.01, upper + lower - 0.004)
	var direction := reach.normalized()
	var along := (upper * upper - lower * lower + distance * distance) / (2.0 * distance)
	var side := (pole - direction * pole.dot(direction)).normalized()
	return from + direction * along + side * sqrt(maxf(0.0, upper * upper - along * along))

func _length(a: String, b: String) -> float:
	return (_rest[b].origin - _rest[a].origin).length()

## Where a bone starts, given how its parent has already been posed.
func _origin(bone: String) -> Vector3:
	var parent: String = PARENTS[bone]
	return _pose[parent] * _offset[bone] if parent != "" else _rest[bone].origin

## Poses a bone by rotating its rest orientation, in model space.
func _rotate_bone(bone: String, turn: Basis, origin: Variant = null) -> void:
	_pose[bone] = Transform3D(turn * _rest[bone].basis, _origin(bone) if origin == null else origin)

## Points a bone at `target`, where its child should end up.
func _aim(bone: String, child: String, target: Vector3) -> void:
	var from: Vector3 = (_rest[child].origin - _rest[bone].origin).normalized()
	var to := (target - _origin(bone)).normalized()
	_rotate_bone(bone, Basis(Quaternion(from, to)))

func _commit() -> void:
	for bone in PARENTS:
		var parent: String = PARENTS[bone]
		var local: Transform3D = _pose[parent].affine_inverse() * _pose[bone] if parent != "" else _pose[bone]
		_skeleton.set_bone_pose_position(_index[bone], local.origin)
		_skeleton.set_bone_pose_rotation(_index[bone], local.basis.get_rotation_quaternion())

func _topple(delta: float) -> void:
	_dead = minf(1.0, _dead + delta / DEATH_SECONDS)
	var fall := _dead * _dead
	_tilt.transform = Transform3D(Basis(Vector3.BACK, fall * 1.48 * _fall_side) * Basis(Vector3.RIGHT, fall * 0.15),
		Vector3(0, fall * 0.24, 0))

func _set_weapon(weapon: Weapon) -> void:
	if weapon == _weapon:
		return
	_weapon = weapon
	if _weapon_model != null:
		_weapon_model.queue_free()
		_weapon_model = null
	if weapon == null:
		return
	_weapon_model = WeaponModel.create(weapon.data)
	_tilt.add_child(_weapon_model)
	if _shadow_only:
		set_shadow_only(true)

## The carrier wears the charge on their back, where everyone can see it.
func _set_bomb(carried: bool) -> void:
	if carried and _bomb == null:
		var path := "%s/amber_charge.glb" % WeaponModel.MODEL_DIR
		if not ResourceLoader.exists(path):
			return
		_bomb = MaterialLibrary.apply((load(path) as PackedScene).instantiate())
		var mount := BoneAttachment3D.new()
		mount.bone_name = "chest"
		_skeleton.add_child(mount)
		mount.add_child(_bomb)
		_bomb.transform = _rest["chest"].affine_inverse() * Transform3D(
			Basis(Vector3.RIGHT, PI * 0.5).scaled(Vector3.ONE * 0.72), Vector3(0, _height * 0.70, 0.25 * _height / 1.85))
		if _shadow_only:
			set_shadow_only(true)
	if _bomb != null:
		_bomb.visible = carried
