## Muzzle flashes, tracers, impacts, casings and explosions.
##
## Listens to Events and draws; the simulation never knows it exists. Every effect
## comes from a small pool, so a five-on-five firefight allocates nothing.
class_name CombatEffects
extends Node3D

const TRACER_SPEED := 260.0
const TRACER_COUNT := 40
const IMPACT_COUNT := 24
const HOLE_COUNT := 90
const FLASH_COUNT := 12
const CASING_COUNT := 24
const MAX_EFFECT_DISTANCE := 90.0

var player_controller: PlayerController

var _tracers: Array[Dictionary] = []
var _flashes: Array[Dictionary] = []
var _casings: Array[Dictionary] = []
var _dust: Array[CPUParticles3D] = []
var _blood: Array[CPUParticles3D] = []
var _holes: Array[MeshInstance3D] = []
var _next := {}

func _ready() -> void:
	for i in TRACER_COUNT:
		_tracers.append({"node": _make_tracer(), "life": 0.0})
	for i in FLASH_COUNT:
		_flashes.append(_make_flash())
	for i in CASING_COUNT:
		_casings.append({"node": _make_casing(), "life": 0.0, "velocity": Vector3.ZERO, "spin": Vector3.ZERO})
	for i in IMPACT_COUNT:
		_dust.append(_make_puff(Color(0.62, 0.54, 0.43, 0.75), 0.22, 9, 2.6))
	for i in IMPACT_COUNT / 2:
		_blood.append(_make_puff(Color(0.42, 0.05, 0.04, 0.85), 0.13, 8, 2.0))
	for i in HOLE_COUNT:
		_holes.append(_make_hole())

	Events.weapon_fired.connect(_on_weapon_fired)
	Events.weapon_hit.connect(_on_weapon_hit)
	Events.grenade_exploded.connect(func(position): explode(position, 1.0))
	Events.bomb_exploded.connect(func(position): explode(position, 4.0))
	Events.round_started.connect(func(_round): _clear_holes())

func _process(delta: float) -> void:
	for tracer in _tracers:
		if tracer["life"] <= 0.0:
			continue
		tracer["life"] -= delta
		var node: MeshInstance3D = tracer["node"]
		node.global_position += tracer["step"] * delta
		node.visible = tracer["life"] > 0.0
	for flash in _flashes:
		if flash["life"] <= 0.0:
			continue
		flash["life"] -= delta
		var strength := maxf(0.0, flash["life"] / 0.05)
		flash["light"].light_energy = strength * 3.5
		flash["quad"].visible = flash["life"] > 0.0
		flash["light"].visible = flash["life"] > 0.0
	for casing in _casings:
		if casing["life"] <= 0.0:
			continue
		casing["life"] -= delta
		casing["velocity"] += Vector3.DOWN * 9.0 * delta
		var node: MeshInstance3D = casing["node"]
		node.global_position += casing["velocity"] * delta
		node.rotation += casing["spin"] * delta
		node.visible = casing["life"] > 0.0

# ------------------------------------------------------------------- events --
func _on_weapon_fired(character: Node, weapon: Weapon, _origin: Vector3, _direction: Vector3) -> void:
	if weapon.is_melee_weapon() or not _in_view(character.global_position):
		return
	var is_local := _is_first_person(character)
	var muzzle := muzzle_of(character)
	if is_local and player_controller.view_model.is_scoped():
		return
	if not weapon.data.suppressed:
		_flash(muzzle, 0.35 if is_local else 1.0, clampf(0.10 + weapon.data.damage * weapon.data.pellets * 0.0016, 0.14, 0.34))
	if is_local and weapon.data.action_style == WeaponData.ActionStyle.SLIDE:
		_eject_casing()

func _on_weapon_hit(character: Node, weapon: Weapon, point: Vector3, target: Node, _zone, _headshot: bool) -> void:
	if weapon.is_melee_weapon():
		if target != null:
			_puff(_blood, "blood", point, Vector3.UP)
		return
	if not weapon.data.suppressed and _in_view(character.global_position):
		_trace(muzzle_of(character), point)
	if target != null:
		_puff(_blood, "blood", point, (character.global_position - point).normalized())
		return
	if not _in_view(point):
		return
	var origin: Vector3 = character.eye_position()
	var direction := (point - origin).normalized()
	var query := PhysicsRayQueryParameters3D.create(point - direction * 0.3, point + direction * 0.3, Character.LAYER_WORLD)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return  # ran out of range in mid-air
	_puff(_dust, "dust", point, hit["normal"])
	_place_hole(point, hit["normal"], clampf(0.05 + weapon.data.damage * 0.0009, 0.06, 0.16))

## Where the barrel of whatever `character` holds is, on screen or in the world.
func muzzle_of(character: Node) -> Vector3:
	if _is_first_person(character):
		return player_controller.view_model.muzzle_global()
	return character.visual.muzzle_position(character)

func _is_first_person(character: Node) -> bool:
	return player_controller != null and is_instance_valid(player_controller) and character == player_controller.character

func _in_view(position: Vector3) -> bool:
	var camera := get_viewport().get_camera_3d()
	return camera != null and camera.global_position.distance_to(position) < MAX_EFFECT_DISTANCE

# ------------------------------------------------------------------ playing --
func _take(pool: Array, key: String) -> Variant:
	var index: int = _next.get(key, 0)
	_next[key] = (index + 1) % pool.size()
	return pool[index]

func _trace(from: Vector3, to: Vector3) -> void:
	var distance := from.distance_to(to)
	if distance < 3.0:
		return
	var tracer: Dictionary = _take(_tracers, "tracer")
	var node: MeshInstance3D = tracer["node"]
	var direction := (to - from) / distance
	var length := minf(5.0, distance * 0.4)
	node.global_position = from + direction * length * 0.5
	node.look_at(to, Vector3.UP if absf(direction.y) < 0.98 else Vector3.RIGHT)
	node.scale = Vector3(1, 1, length)
	node.visible = true
	tracer["life"] = (distance - length) / TRACER_SPEED
	tracer["step"] = direction * TRACER_SPEED

func _flash(at: Vector3, size: float, radius: float) -> void:
	var flash: Dictionary = _take(_flashes, "flash")
	flash["life"] = 0.05
	flash["quad"].global_position = at
	flash["quad"].scale = Vector3.ONE * radius * size * randf_range(1.6, 2.4)
	(flash["quad"].material_override as StandardMaterial3D).uv1_offset.x = 0.0
	flash["light"].global_position = at

func _eject_casing() -> void:
	var view := player_controller.view_model
	if view.weapon_model == null:
		return
	var casing: Dictionary = _take(_casings, "casing")
	var node: MeshInstance3D = casing["node"]
	var basis_now := view.global_basis.orthonormalized()
	node.global_position = view.weapon_model.global_transform * view.weapon_model.marker("eject")
	node.global_basis = basis_now.scaled(Vector3.ONE * ViewModel.RIG_SCALE)
	casing["velocity"] = basis_now * Vector3(randf_range(0.8, 1.2), randf_range(0.7, 1.1), randf_range(0.0, 0.3)) \
		+ player_controller.character.velocity
	casing["spin"] = Vector3(randf_range(-20, 20), randf_range(-20, 20), 0)
	casing["life"] = 0.5

func _puff(pool: Array[CPUParticles3D], key: String, at: Vector3, normal: Vector3) -> void:
	var particles: CPUParticles3D = _take(pool, key)
	particles.global_position = at + normal * 0.03
	particles.direction = normal
	particles.restart()

func _place_hole(at: Vector3, normal: Vector3, size: float) -> void:
	var hole: MeshInstance3D = _take(_holes, "hole")
	hole.global_position = at + normal * 0.012
	hole.look_at(at - normal, Vector3.UP if absf(normal.y) < 0.95 else Vector3.RIGHT)
	hole.rotate_object_local(Vector3.BACK, randf() * TAU)
	hole.scale = Vector3.ONE * size * randf_range(0.8, 1.25)
	hole.visible = true

func _clear_holes() -> void:
	for hole in _holes:
		hole.visible = false

## A one-off blast: light, fireball, smoke and thrown dirt.
func explode(at: Vector3, power: float) -> void:
	var root := Node3D.new()
	add_child(root)
	root.global_position = at + Vector3.UP * 0.3
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.62, 0.25)
	light.omni_range = 14.0 * sqrt(power)
	light.light_energy = 9.0
	root.add_child(light)
	var reach := sqrt(power)
	for layer in [
		{"color": Color(1.0, 0.62, 0.20, 0.95), "size": 1.5, "amount": 14, "speed": 6.5, "life": 0.35, "glow": true},
		{"color": Color(0.20, 0.17, 0.15, 0.80), "size": 2.4, "amount": 18, "speed": 4.0, "life": 1.9, "glow": false},
		{"color": Color(0.42, 0.33, 0.24, 1.0), "size": 0.20, "amount": 26, "speed": 11.0, "life": 1.1, "glow": false},
	]:
		var burst := _make_puff(layer["color"], layer["size"] * reach, int(layer["amount"] * reach), layer["speed"] * reach, layer["glow"])
		remove_child(burst)
		root.add_child(burst)
		burst.lifetime = layer["life"] * (1.0 if power < 2.0 else 1.8)
		burst.spread = 85.0
		burst.direction = Vector3.UP
		burst.gravity = Vector3(0, -9.0 if layer["size"] < 0.5 else 0.6, 0)
		burst.restart()
	var tween := create_tween()
	tween.tween_property(light, "light_energy", 0.0, 0.45)
	tween.tween_interval(3.5)
	tween.tween_callback(root.queue_free)

# ----------------------------------------------------------------- building --
func _make_tracer() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.016, 0.016, 1.0)
	node.mesh = box
	node.material_override = _glow_material(Color(1.0, 0.80, 0.42, 0.55), 2.2)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible = false
	add_child(node)
	return node

func _make_flash() -> Dictionary:
	var quad := MeshInstance3D.new()
	quad.mesh = QuadMesh.new()
	var material := _glow_material(Color(1.0, 0.72, 0.34, 1.0), 3.0)
	material.albedo_texture = _flash_texture()
	material.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	material.billboard_keep_scale = true
	quad.material_override = material
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	quad.visible = false
	add_child(quad)
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.72, 0.42)
	light.omni_range = 7.0
	light.visible = false
	add_child(light)
	return {"quad": quad, "light": light, "life": 0.0}

func _make_casing() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 0.005
	cylinder.bottom_radius = 0.006
	cylinder.height = 0.036
	cylinder.radial_segments = 6
	cylinder.rings = 0
	node.mesh = cylinder
	node.material_override = MaterialLibrary.get_material(&"brass")
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible = false
	add_child(node)
	return node

func _make_puff(color: Color, size: float, amount: int, speed: float, glowing: bool = false) -> CPUParticles3D:
	var particles := CPUParticles3D.new()
	particles.emitting = false
	particles.one_shot = true
	particles.explosiveness = 0.95
	particles.amount = amount
	particles.lifetime = 0.55
	particles.spread = 38.0
	particles.gravity = Vector3(0, -2.5, 0)
	particles.initial_velocity_min = speed * 0.25
	particles.initial_velocity_max = speed
	particles.damping_min = speed * 1.2
	particles.damping_max = speed * 1.8
	particles.angle_max = 360.0
	particles.scale_amount_min = 0.6
	particles.scale_amount_max = 1.3
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(1, 1.0))
	particles.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, color)
	fade.set_color(1, Color(color, 0.0))
	particles.color_ramp = fade
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.vertex_color_use_as_albedo = true
	material.albedo_texture = _soft_texture()
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	if glowing:
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	quad.material = material
	particles.mesh = quad
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(particles)
	return particles

func _make_hole() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = _hole_mesh()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible = false
	node.visibility_range_end = 40.0
	add_child(node)
	return node

static func _glow_material(color: Color, energy: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = Color(color.r * energy, color.g * energy, color.b * energy, color.a)
	return material

static var _textures := {}

static func _soft_texture() -> Texture2D:
	return _radial_texture("soft", [0.0, 0.45, 1.0], [Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)])

static func _radial_texture(key: String, offsets: Array, colors: Array) -> Texture2D:
	if not _textures.has(key):
		var gradient := Gradient.new()
		gradient.offsets = PackedFloat32Array(offsets)
		gradient.colors = PackedColorArray(colors)
		var texture := GradientTexture2D.new()
		texture.gradient = gradient
		texture.fill = GradientTexture2D.FILL_RADIAL
		texture.fill_from = Vector2(0.5, 0.5)
		texture.fill_to = Vector2(1.0, 0.5)
		texture.width = 64
		texture.height = 64
		_textures[key] = texture
	return _textures[key]

## A ragged star: petals of flame around a hot core.
static func _flash_texture() -> Texture2D:
	if not _textures.has("flash"):
		var image := Image.create(96, 96, false, Image.FORMAT_RGBA8)
		for y in 96:
			for x in 96:
				var p := (Vector2(x, y) - Vector2(47.5, 47.5)) / 47.5
				var petal := 0.34 + 0.30 * pow(absf(cos(p.angle() * 2.5)), 3.0) + 0.14 * sin(p.angle() * 7.0 + 1.0)
				var alpha := clampf(1.0 - p.length() / maxf(petal, 0.05), 0.0, 1.0)
				image.set_pixel(x, y, Color(1, 0.75 + 0.25 * alpha, 0.45 + 0.55 * alpha, alpha))
		_textures["flash"] = ImageTexture.create_from_image(image)
	return _textures["flash"]

static func _hole_mesh() -> QuadMesh:
	if not _textures.has("hole"):
		var quad := QuadMesh.new()
		var material := StandardMaterial3D.new()
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.albedo_texture = _radial_texture("hole_map", [0.0, 0.32, 0.5, 1.0],
			[Color(0.03, 0.025, 0.02, 0.95), Color(0.05, 0.04, 0.03, 0.9), Color(0.75, 0.68, 0.58, 0.35), Color(0.75, 0.68, 0.58, 0)])
		material.roughness = 1.0
		quad.material = material
		_textures["hole"] = quad
	return _textures["hole"]
