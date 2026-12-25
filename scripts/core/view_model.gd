## First-person view model: your own claws and the gun they hold.
##
## Purely cosmetic. Every movement is derived from weapon state the simulation
## already tracks (reload fraction, time since the last shot, draw time), so the
## animation can never disagree with the gameplay.
##
## The rig is drawn at RIG_SCALE and proportionally closer to the camera. It looks
## identical, but is too small to poke through walls.
class_name ViewModel
extends Node3D

const RIG_SCALE := 0.35
const HIP_LONG := Vector3(0.150, -0.165, -0.300)
const HIP_SHORT := Vector3(0.130, -0.150, -0.440)
const EYE_RELIEF_LONG := 0.215
const EYE_RELIEF_SHORT := 0.400
const ARM_RIGHT := "res://assets/models/characters/arm_right.glb"
const ARM_LEFT := "res://assets/models/characters/arm_left.glb"

var weapon_model: WeaponModel
## 0 = hip, 1 = fully aimed.
var ads_blend: float = 0.0

var _rig := Node3D.new()
var _arm_right: Node3D
var _arm_left: Node3D
var _arm_class: StringName = &""
var _weapon: Weapon
var _kick: float = 0.0
var _sway := Vector2.ZERO
var _last_look := Vector2.ZERO
var _sprint_blend: float = 0.0
var _swing: int = 0
var _bob_time: float = 0.0

func _ready() -> void:
	add_child(_rig)
	Events.weapon_fired.connect(func(character, weapon, _o, _d):
		if character == Game.local_player():
			_swing += 1
			add_kick(clampf(0.35 + weapon.data.recoil_vertical * 0.35, 0.3, 1.2)))

func add_kick(amount: float) -> void:
	_kick = minf(1.5, _kick + amount)

## True while the magnified view replaces the gun.
func is_scoped() -> bool:
	return _weapon != null and _weapon.data.scoped and ads_blend > 0.88

func muzzle_global() -> Vector3:
	return weapon_model.muzzle_global() if weapon_model != null else global_position

func update(delta: float, character: Character) -> void:
	var weapon := character.inventory.active_weapon()
	_set_arms(character)
	_set_weapon(weapon)
	visible = weapon != null and character.health.alive
	if weapon == null or not visible:
		return

	var aiming: bool = character.intent.aim and weapon.data.ads_zoom > 1.0 and not weapon.reloading
	ads_blend = move_toward(ads_blend, 1.0 if aiming else 0.0, delta / maxf(0.01, weapon.data.ads_time))
	_rig.visible = not is_scoped()
	_kick = lerpf(_kick, 0.0, minf(1.0, delta * 13.0))

	var amount: float = Settings.get_value(&"weapon_sway")
	var speed := character.horizontal_speed()
	var sprinting: bool = character.intent.sprint and speed > 4.0 and not character.intent.fire
	_sprint_blend = move_toward(_sprint_blend, 1.0 if sprinting else 0.0, delta * 5.0)
	_bob_time += delta * clampf(speed, 0.0, 9.0) * 1.35
	var look := Vector2(character.yaw, character.pitch)
	var turn := Vector2(wrapf(look.x - _last_look.x, -PI, PI), look.y - _last_look.y)
	_last_look = look
	_sway = _sway.lerp((turn * 1.4).limit_length(0.09), minf(1.0, delta * 9.0))

	if weapon.is_melee_weapon():
		_pose_claws(weapon, speed, amount)
		return
	_pose_weapon(character, weapon, speed, amount)

func _pose_weapon(character: Character, weapon: Weapon, speed: float, amount: float) -> void:
	var short := weapon.data.category == GameEnums.WeaponCategory.PISTOL
	var sight := weapon_model.marker("sight")
	var aimed := Vector3(-sight.x, -sight.y, -(EYE_RELIEF_SHORT if short else EYE_RELIEF_LONG) - sight.z)
	var blend := smoothstep(0.0, 1.0, ads_blend)
	var place := (HIP_SHORT if short else HIP_LONG).lerp(aimed, blend)
	var turn := Vector3.ZERO

	# Walk bob, breathing and the drag of a quick turn.
	var loose := amount * lerpf(1.0, 0.12, blend)
	var stride := clampf(speed / 6.0, 0.0, 1.0) * float(character.is_on_floor())
	place += Vector3(sin(_bob_time) * 0.011, -absf(cos(_bob_time)) * 0.013, 0) * stride * loose
	place.y += sin(Time.get_ticks_msec() * 0.0016) * 0.0022 * loose
	place += Vector3(_sway.x * 0.28, _sway.y * -0.22, 0) * loose
	turn += Vector3(_sway.y * 0.9, _sway.x * 1.1, _sway.x * 1.6) * loose

	# Sprinting drops the muzzle across the chest.
	place += Vector3(-0.03, -0.05, 0.05) * _sprint_blend * (1.0 - blend)
	turn += Vector3(-0.35, 0.65, 0.12) * _sprint_blend * (1.0 - blend)

	# Recoil: straight back, muzzle up, a little roll.
	place += Vector3(0, 0.004, 0.055) * _kick * lerpf(1.0, 0.55, blend)
	turn += Vector3(0.10, 0.0, 0.03 * (1 if _swing % 2 == 0 else -1)) * _kick * lerpf(1.0, 0.25, blend)

	# Drawing the weapon.
	var draw := clampf(weapon.equip_remaining / maxf(0.05, weapon.data.equip_time), 0.0, 1.0)
	place += Vector3(0.02, -0.26, 0.06) * draw * draw
	turn += Vector3(-0.8, 0.2, 0.0) * draw * draw

	# Reload: roll the gun over so the magazine well can be reached.
	var hand := weapon_model.marker("foregrip")
	if weapon.reloading:
		var t := weapon.reload_fraction()
		var hold := smoothstep(0.0, 0.14, t) - smoothstep(0.84, 1.0, t)
		var reach := smoothstep(0.02, 0.16, t) - smoothstep(0.70, 0.84, t)
		var magazine := weapon_model.magazine_position()
		if weapon.data.reload_per_round:
			hold = 1.0
			reach = sin(PI * t)
			magazine = weapon_model.marker("eject") + Vector3(0, -0.09, 0)
		place += Vector3(-0.045, 0.030, 0.01) * hold
		turn += Vector3(0.22, 0.16, -0.42) * hold
		hand = hand.lerp(magazine + Vector3(0, 0.05 if weapon_model.magazine_loads_from_above() else -0.05, 0), reach)

	_rig.transform = Transform3D(Basis.from_euler(turn), place)
	weapon_model.position = Vector3.ZERO
	weapon_model.animate(weapon)
	if _arm_right != null:
		_arm_right.transform = Transform3D(Basis.IDENTITY, Vector3(0, -0.040, 0.004))
	if _arm_left != null:
		_arm_left.transform = Transform3D(Basis.from_euler(Vector3(0, 0, 0.75 if short else 0.0)), hand)
	_apply_scale()

func _pose_claws(weapon: Weapon, speed: float, amount: float) -> void:
	var since := weapon.time_since_last_shot
	var slash := sin(PI * clampf(since / 0.30, 0.0, 1.0)) if since < 0.30 else 0.0
	var right_leads := _swing % 2 == 1
	var bob := Vector3(sin(_bob_time) * 0.012, -absf(cos(_bob_time)) * 0.014, 0) * clampf(speed / 6.0, 0.0, 1.0) * amount
	var draw := clampf(weapon.equip_remaining / maxf(0.05, weapon.data.equip_time), 0.0, 1.0)
	_rig.transform = Transform3D(Basis.IDENTITY, bob + Vector3(0, -0.22 * draw, 0))
	for side in [1, -1]:
		var arm: Node3D = _arm_right if side == 1 else _arm_left
		if arm == null:
			continue
		var lead := slash if (side == 1) == right_leads else 0.0
		var place := Vector3(0.20 * side, -0.19, -0.40).lerp(Vector3(-0.10 * side, -0.02, -0.52), lead)
		arm.transform = Transform3D(Basis.from_euler(Vector3(0.85 - lead * 0.9, (0.25 + lead * 0.6) * side, (0.35 + lead * 0.5) * side)), place)
	_apply_scale()

func _apply_scale() -> void:
	var mirror := -1.0 if Settings.get_value(&"left_handed") else 1.0
	scale = Vector3(RIG_SCALE * mirror, RIG_SCALE, RIG_SCALE)

func _set_weapon(weapon: Weapon) -> void:
	if weapon == _weapon:
		return
	_weapon = weapon
	ads_blend = 0.0
	if weapon_model != null:
		weapon_model.queue_free()
		weapon_model = null
	if weapon == null:
		return
	weapon_model = WeaponModel.create(weapon.data)
	_rig.add_child(weapon_model)
	for mesh: MeshInstance3D in weapon_model.find_children("*", "MeshInstance3D", true, false):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _set_arms(character: Character) -> void:
	if character.class_id == _arm_class or not ResourceLoader.exists(ARM_RIGHT):
		return
	_arm_class = character.class_id
	for arm in [_arm_right, _arm_left]:
		if arm != null:
			arm.queue_free()
	_arm_right = _make_arm(ARM_RIGHT, character)
	_arm_left = _make_arm(ARM_LEFT, character)

func _make_arm(path: String, character: Character) -> Node3D:
	var arm: Node3D = (load(path) as PackedScene).instantiate()
	DinosaurModel.dress(arm, character.class_data, character.team_color())
	for mesh: MeshInstance3D in arm.find_children("*", "MeshInstance3D", true, false):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rig.add_child(arm)
	return arm
