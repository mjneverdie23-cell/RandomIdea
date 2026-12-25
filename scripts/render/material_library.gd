## Every shared material in the game, by name.
##
## Models carry material *names* only ("rock", "bark", "polymer"). `apply()` swaps
## each one for the real thing from here, so a surface is authored once, textures are
## never duplicated inside models, and restyling the whole game is an edit to
## DEFINITIONS.
class_name MaterialLibrary
extends RefCounted

const TEXTURE_DIR := "res://assets/textures"
const SHADER_DIR := "res://assets/shaders"

## surface: base name of the <surface>_albedo/_normal/_orm maps.
const DEFINITIONS := {
	&"rock": {"shader": "surface", "surface": "rock", "moss": 0.55, "tint": Color(1.12, 1.05, 0.96)},
	&"bark": {"shader": "surface", "surface": "bark", "moss": 0.25, "tint": Color(1.25, 1.2, 1.15)},
	&"wood": {"shader": "surface", "surface": "wood"},
	&"bone": {"shader": "surface", "surface": "bone"},
	&"rope": {"shader": "surface", "surface": "wood", "tint": Color(1.05, 0.92, 0.66), "uv": Vector2(2, 2)},
	&"moss": {"shader": "surface", "surface": "moss"},
	&"eggshell": {"shader": "surface", "surface": "bone", "tint": Color(1.12, 1.1, 1.08), "uv": Vector2(0.4, 0.4), "roughness": 0.7},
	&"hide_sauropod": {"shader": "surface", "surface": "scales", "tint": Color(0.42, 0.44, 0.38)},
	&"fern_card": {"shader": "foliage", "card": "fern_card", "tint": Color(0.80, 0.80, 0.74)},
	&"cycad_card": {"shader": "foliage", "card": "cycad_card", "sway": 0.035, "tint": Color(0.92, 0.84, 0.78)},
	&"grass_card": {"shader": "foliage", "card": "grass_card", "sway": 0.16, "tint": Color(0.92, 0.88, 0.80)},
	&"leaves_card": {"shader": "foliage", "card": "leaves_card", "sway": 0.03, "tint": Color(0.95, 0.90, 0.80)},
	&"needles_card": {"shader": "foliage", "card": "needles_card", "sway": 0.02, "tint": Color(1.05, 0.98, 0.86)},
	# --- dinosaurs: hide, membrane and team_cloth come from DinosaurModel.dress() ---
	&"claw": {"surface": "bone", "tint": Color(0.17, 0.14, 0.12), "roughness": 0.5},
	&"beak": {"surface": "bone", "tint": Color(0.72, 0.55, 0.34), "roughness": 0.6},
	&"plate": {"shader": "surface", "surface": "rock", "tint": Color(0.92, 0.82, 0.66), "uv": Vector2(1.6, 1.6)},
	&"mouth": {"surface": "scales", "tint": Color(0.55, 0.20, 0.20), "roughness": 0.5},
	&"webbing": {"surface": "polymer", "tint": Color(0.30, 0.24, 0.17), "roughness": 1.3},
	# --- weapons: `metal` and `polymer` are greyscale maps, tinted per finish ---
	&"metal": {"surface": "metal", "tint": Color(0.36, 0.37, 0.40), "metallic": 0.55},
	&"steel": {"surface": "metal", "tint": Color(0.86, 0.87, 0.90), "roughness": 0.75, "metallic": 0.7},
	&"parkerized": {"surface": "metal", "tint": Color(0.46, 0.47, 0.43), "roughness": 1.15, "metallic": 0.45},
	&"brass": {"surface": "metal", "tint": Color(1.0, 0.76, 0.36), "roughness": 0.7, "metallic": 0.7},
	&"polymer": {"surface": "polymer", "tint": Color(0.23, 0.235, 0.25)},
	&"tan": {"surface": "polymer", "tint": Color(0.86, 0.70, 0.48)},
	&"olive": {"surface": "polymer", "tint": Color(0.40, 0.44, 0.27)},
	&"walnut": {"surface": "wood", "tint": Color(0.82, 0.47, 0.28), "roughness": 0.62},
	&"birch": {"surface": "wood", "tint": Color(1.25, 0.88, 0.52), "roughness": 0.7},
	&"grip_wrap": {"surface": "bark", "tint": Color(0.95, 0.70, 0.52), "uv": Vector2(1.4, 1.4)},
}

static var _cache: Dictionary = {}
static var _meshes: Dictionary = {}

static func get_material(material_name: StringName) -> Material:
	if not _cache.has(material_name):
		_cache[material_name] = _build(material_name)
	return _cache[material_name]

## Replaces every named surface under `root`. Returns `root` for chaining.
static func apply(root: Node) -> Node:
	for mesh_instance: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		apply_to_mesh_instance(mesh_instance)
	if root is MeshInstance3D:
		apply_to_mesh_instance(root)
	return root

static func apply_to_mesh_instance(mesh_instance: MeshInstance3D) -> void:
	for surface in mesh_instance.mesh.get_surface_count():
		var material := resolve(mesh_instance.mesh.surface_get_material(surface))
		if material != null:
			mesh_instance.set_surface_override_material(surface, material)

## Library material for an imported one, or null to keep the original.
static func resolve(imported: Material) -> Material:
	if imported == null:
		return null
	return get_material(StringName(imported.resource_name))

## The single mesh inside a prop or foliage GLB, with library materials assigned.
## Cached: every instance of a prop shares one mesh.
static func mesh(path: String) -> Mesh:
	if not _meshes.has(path):
		var scene: Node = (load(path) as PackedScene).instantiate()
		var source: MeshInstance3D = scene if scene is MeshInstance3D else scene.find_children("*", "MeshInstance3D", true, false)[0]
		var shared: Mesh = source.mesh.duplicate()
		for surface in shared.get_surface_count():
			var material := resolve(shared.surface_get_material(surface))
			if material != null:
				shared.surface_set_material(surface, material)
		_meshes[path] = shared
		scene.free()
	return _meshes[path]

static func has_material(material_name: StringName) -> bool:
	return DEFINITIONS.has(material_name) or material_name in [&"amber", &"glass", &"far_rock", &"lens", &"ptero_wing", &"eye", &"pupil"]

static func texture(file: String) -> Texture2D:
	return load("%s/%s.webp" % [TEXTURE_DIR, file])

static func shader_material(shader: String, textures: Dictionary, values: Dictionary = {}) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = load("%s/%s.gdshader" % [SHADER_DIR, shader])
	for parameter in textures:
		material.set_shader_parameter(parameter, texture(textures[parameter]))
	for parameter in values:
		material.set_shader_parameter(parameter, values[parameter])
	return material

static func _build(material_name: StringName) -> Material:
	match material_name:
		&"amber": return _amber()
		&"glass": return _glass()
		&"lens": return _lens()
		&"eye": return _flat(Color(0.95, 0.62, 0.12), 0.12, 0.35)
		&"pupil": return _flat(Color(0.015, 0.012, 0.01), 0.2)
		&"far_rock": return _far_rock()
		&"ptero_wing": return shader_material("pterosaur", {})
	var data: Dictionary = DEFINITIONS.get(material_name, {})
	if data.is_empty():
		return null
	var tint: Color = data.get("tint", Color.WHITE)
	match data.get("shader", ""):
		"surface":
			var base: String = data["surface"]
			return shader_material("surface", {
				"albedo_map": base + "_albedo", "normal_map": base + "_normal",
				"orm_map": base + "_orm", "moss_map": "moss_albedo", "noise_map": "noise",
			}, {
				"tint": tint, "uv_scale": data.get("uv", Vector2.ONE),
				"moss_amount": data.get("moss", 0.0), "roughness_scale": data.get("roughness", 1.0),
			})
		"foliage":
			return shader_material("foliage", {"albedo_map": data["card"]}, {"tint": tint, "sway": data.get("sway", 0.06)})
	return _standard(data, tint)

static func _standard(data: Dictionary, tint: Color) -> StandardMaterial3D:
	var base: String = data["surface"]
	var material := StandardMaterial3D.new()
	material.albedo_texture = texture(base + "_albedo")
	material.albedo_color = tint
	material.vertex_color_use_as_albedo = true
	material.normal_enabled = true
	material.normal_texture = texture(base + "_normal")
	var orm := texture(base + "_orm")
	material.ao_enabled = true
	material.ao_texture = orm
	material.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	material.roughness_texture = orm
	material.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	material.roughness = data.get("roughness", 1.0)
	material.metallic_texture = orm
	material.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	material.metallic = data.get("metallic", 1.0)
	var uv: Vector2 = data.get("uv", Vector2.ONE)
	material.uv1_scale = Vector3(uv.x, uv.y, 1)
	return material

static func _amber() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(1.0, 0.52, 0.08)
	material.vertex_color_use_as_albedo = true
	material.roughness = 0.12
	material.metallic_specular = 0.8
	material.emission_enabled = true
	material.emission = Color(1.0, 0.36, 0.02)
	material.emission_energy_multiplier = 0.55
	material.rim_enabled = true
	material.rim = 0.7
	return material

static func _glass() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.05, 0.12, 0.16)
	material.metallic = 0.7
	material.roughness = 0.05
	return material

## Red-dot reticle glass.
static func _lens() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.35, 0.10, 0.08, 0.16)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = 0.05
	material.metallic_specular = 0.9
	return material

static func _flat(color: Color, roughness: float, glow: float = 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	material.emission_enabled = glow > 0.0
	material.emission = color
	material.emission_energy_multiplier = glow
	return material

static func _far_rock() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_texture = texture("rock_albedo")
	material.albedo_color = Color(0.62, 0.66, 0.66)
	material.uv1_triplanar = true
	material.uv1_world_triplanar = true
	material.uv1_scale = Vector3.ONE * 0.012
	material.roughness = 1.0
	return material
