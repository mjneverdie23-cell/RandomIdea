## ===========================================================================
##  THE WEAPON SWAP POINT
## ===========================================================================
## A gun you can look at, used by the first-person view, by other characters'
## hands and by the menus.
##
## Loads `assets/models/weapons/<model_key>.glb`. The origin is the top of the
## pistol grip and the muzzle points down -Z. Everything below is optional - a GLB
## that lacks a part simply does not animate it:
##
##   mag, action                         moving meshes
##   muzzle, eject, sight, foregrip      empty markers
##
## To replace a gun, overwrite its GLB. To build one in code, register a factory:
##   WeaponModel.register(&"rifle_ranger", func(data): return my_node3d)
class_name WeaponModel
extends Node3D

const MODEL_DIR := "res://assets/models/weapons"

## model key -> Callable(weapon_data) -> Node3D
static var factories: Dictionary = {}
static var _scenes: Dictionary = {}

var data: WeaponData
var _mag: Node3D
var _action: Node3D
var _action_pivot := Vector3.ZERO
var _markers := {}

static func register(model_key: StringName, factory: Callable) -> void:
	factories[model_key] = factory

static func path_for(weapon_data: WeaponData) -> String:
	return "%s/%s.glb" % [MODEL_DIR, weapon_data.model_key]

static func has_art(weapon_data: WeaponData) -> bool:
	return factories.has(weapon_data.model_key) or \
		(weapon_data.model_key != &"" and ResourceLoader.exists(path_for(weapon_data)))

static func create(weapon_data: WeaponData) -> WeaponModel:
	var model := WeaponModel.new()
	model.name = "WeaponModel"
	model.data = weapon_data
	if factories.has(weapon_data.model_key):
		model.add_child((factories[weapon_data.model_key] as Callable).call(weapon_data))
	elif has_art(weapon_data):
		var path := path_for(weapon_data)
		if not _scenes.has(path):
			_scenes[path] = load(path)
		model.add_child(MaterialLibrary.apply((_scenes[path] as PackedScene).instantiate()))
	elif not weapon_data.is_melee():
		model.add_child(_placeholder(weapon_data))
	model._bind()
	return model

func _bind() -> void:
	_mag = find_child("mag", true, false)
	_action = find_child("action", true, false)
	if _action is MeshInstance3D:
		_action_pivot = (_action as MeshInstance3D).mesh.get_aabb().get_center()
	for marker_name in ["muzzle", "eject", "sight", "foregrip"]:
		var marker := find_child(marker_name, true, false) as Node3D
		_markers[marker_name] = marker.position if marker != null else Vector3(0, 0.03, -0.3)

## Local position of "muzzle", "eject", "sight" or "foregrip".
func marker(marker_name: String) -> Vector3:
	return _markers[marker_name]

func muzzle_global() -> Vector3:
	return global_transform * marker("muzzle")

## Where the magazine sits, for a hand reaching to change it.
func magazine_position() -> Vector3:
	if _mag is MeshInstance3D:
		return _mag.position + (_mag as MeshInstance3D).mesh.get_aabb().get_center()
	return marker("eject")

func magazine_loads_from_above() -> bool:
	return _mag is MeshInstance3D and (_mag as MeshInstance3D).mesh.get_aabb().get_center().y > 0.01

## Poses the moving parts from the simulation's own timers, so nothing can drift.
func animate(weapon: Weapon) -> void:
	if _action != null:
		_animate_action(weapon)
	if _mag == null:
		return
	var out := 0.0
	if weapon.reloading and not weapon.data.reload_per_round:
		var t := weapon.reload_fraction()
		out = smoothstep(0.16, 0.34, t) - smoothstep(0.52, 0.68, t)
	_mag.position = Vector3(0, 0.30 if magazine_loads_from_above() else -0.30, 0.06) * out
	_mag.visible = out < 0.97

func _animate_action(weapon: Weapon) -> void:
	var since := weapon.time_since_last_shot
	var back := 0.0
	match weapon.data.action_style:
		WeaponData.ActionStyle.MANUAL:
			back = sin(PI * clampf((since - 0.16) / 0.42, 0.0, 1.0)) * 0.075
		WeaponData.ActionStyle.CYLINDER:
			var turn := Basis(Vector3.BACK, smoothstep(0.0, 0.14, since) * TAU / 6.0)
			_action.transform = Transform3D(turn, _action_pivot - turn * _action_pivot)
			return
		_:
			back = maxf(0.0, 1.0 - since / 0.075) * 0.032
	if weapon.reloading:
		back = maxf(back, sin(PI * clampf((weapon.reload_fraction() - 0.80) / 0.16, 0.0, 1.0)) * 0.05)
	_action.position = Vector3(0, 0, back)

## Only seen when a weapon has no GLB yet.
static func _placeholder(weapon_data: WeaponData) -> Node3D:
	var length := minf(0.9, 0.25 + weapon_data.range / 220.0)
	var body := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.05, 0.08, length)
	body.mesh = box
	var material := StandardMaterial3D.new()
	material.albedo_color = weapon_data.color
	body.material_override = material
	body.position = Vector3(0, 0.03, -length * 0.35)
	return body
