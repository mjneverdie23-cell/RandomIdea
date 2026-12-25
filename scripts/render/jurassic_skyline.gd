## Everything beyond the cliffs: mountains, a smoking volcano, grazing sauropods and
## circling pterosaurs. Pure scenery - no collision and no gameplay meaning.
class_name JurassicSkyline
extends Node3D

const BACKDROP := "res://assets/models/backdrop/%s.glb"
const FLOCK_SIZE := 7

var _flock: Array[MeshInstance3D] = []
var _herd: Array[MeshInstance3D] = []
var _time: float = 0.0

func build(dresser: JurassicDresser, bounds: AABB) -> void:
	var centre := bounds.get_center() * Vector3(1, 0, 1)
	for i in 6:
		var ridge := _add("ridge", centre + Vector3(0, -4, 0), TAU * i / 6.0, Vector3(1.0, 1.0 + 0.25 * sin(i * 2.1), 1.0))
		ridge.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var volcano := _add("volcano", centre + Vector3(-70, -6, 480), 0.0, Vector3.ONE * 1.1)
	volcano.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add_plume(volcano.position + Vector3(0, 186, 0))

	# On the plateaus between the lanes, so a neck shows above mid and both flanks.
	for grazer in [[Vector2(-23, -18), 0.5, 0.92], [Vector2(25, -30), -2.4, 0.78], [Vector2(-72, 58), 2.2, 1.0]]:
		var at: Vector2 = grazer[0]
		_herd.append(_add("sauropod", Vector3(at.x, dresser.cliff_height(at, 8.0) - 1.6, at.y), grazer[1], Vector3.ONE * float(grazer[2])))
	for i in FLOCK_SIZE:
		var ptero := _add("pterosaur", Vector3.ZERO, 0.0, Vector3.ONE * (0.9 + 0.25 * (i % 3)))
		ptero.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_flock.append(ptero)

func _add(model: String, at: Vector3, yaw: float, size: Vector3) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = model.to_pascal_case()
	instance.mesh = MaterialLibrary.mesh(BACKDROP % model)
	instance.position = at
	instance.rotation.y = yaw
	instance.scale = size
	add_child(instance, true)
	return instance

func _add_plume(at: Vector3) -> void:
	var plume := MeshInstance3D.new()
	plume.name = "Plume"
	var quad := QuadMesh.new()
	quad.size = Vector2(260, 260)
	quad.center_offset = Vector3(60, 118, 0)
	plume.mesh = quad
	var material := ShaderMaterial.new()
	material.shader = load("res://assets/shaders/plume.gdshader")
	material.set_shader_parameter("noise_map", MaterialLibrary.texture("noise"))
	plume.material_override = material
	plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plume.position = at
	add_child(plume)

func _process(delta: float) -> void:
	_time += delta
	for i in _flock.size():
		var radius := 46.0 + 13.0 * i
		var angle := _time * (0.085 + 0.012 * (i % 3)) * (1.0 if i % 2 == 0 else -1.0) + i * 2.4
		var at := Vector3(cos(angle) * radius, 46.0 + 5.0 * i + sin(_time * 0.3 + i) * 3.0, sin(angle) * radius)
		var heading := -1.0 if i % 2 == 0 else 1.0
		_flock[i].position = at
		_flock[i].rotation = Vector3(0, -angle + (PI if heading < 0.0 else 0.0), 0.32 * heading)
	for i in _herd.size():
		# A slow weight shift: enough to read as alive at this distance.
		_herd[i].rotation.x = sin(_time * 0.23 + i * 2.0) * 0.018
		_herd[i].rotation.z = sin(_time * 0.17 + i) * 0.012
