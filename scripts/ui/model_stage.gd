## A lit turntable for showing a weapon or a dinosaur inside a menu.
##
## Has its own 3D world, so nothing here touches the match. Drag to turn the model.
class_name ModelStage
extends SubViewportContainer

const SPIN := 0.35

var _viewport := SubViewport.new()
var _camera := Camera3D.new()
var _pivot := Node3D.new()
var _model: Node3D
var _weapon: Weapon
var _angle: float = 0.0
var _dragging: bool = false
var _idle: float = 0.0

func _ready() -> void:
	stretch = true
	_viewport.own_world_3d = true
	_viewport.transparent_bg = true
	_viewport.msaa_3d = Viewport.MSAA_4X
	add_child(_viewport)
	light(_viewport, false)
	_viewport.add_child(_pivot)
	_camera.fov = 28.0
	_viewport.add_child(_camera)
	_camera.make_current()

## `flat` drops the shadows, for icons.
static func light(world: Node, flat: bool) -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color.BLACK
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("a9b7bd")
	environment.ambient_light_energy = 1.25 if flat else 0.8
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = environment
	world.add_child(holder)
	for lamp in [
			[Vector3(-38, 128, 0), Color("ffe3b8"), 2.6],   # key, over the left shoulder
			[Vector3(-18, 42, 0), Color("ffd9a0"), 1.2],
			[Vector3(-24, -110, 0), Color("8fc3ff"), 1.6]]:  # cool rim
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = lamp[0]
		sun.light_color = lamp[1]
		sun.light_energy = lamp[2]
		world.add_child(sun)

static func bounds_of(root: Node3D) -> AABB:
	var bounds := AABB()
	for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var to_root := Transform3D.IDENTITY
		var node: Node = mesh
		while node != root:
			if node is Node3D:
				to_root = (node as Node3D).transform * to_root
			node = node.get_parent()
		var box := to_root * mesh.get_aabb()
		bounds = box if bounds.size == Vector3.ZERO else bounds.merge(box)
	return bounds

func show_weapon(data: WeaponData) -> void:
	_clear()
	if not WeaponModel.has_art(data):
		return
	_model = WeaponModel.create(data)
	var bounds := bounds_of(_model)
	_model.position = -bounds.get_center()
	_pivot.add_child(_model)
	_pivot.position = Vector3.ZERO
	_frame(Vector3.ZERO, maxf(bounds.size.z * 0.62, bounds.size.y * 1.5), 0.10)
	_angle = PI * 0.5 + 0.25

func show_class(class_data: CharacterClassData, team_color: Color, weapon_id: StringName) -> void:
	_clear()
	_model = CharacterModels.create(class_data, team_color)
	if _model is DinosaurModel:
		_model.always_pose = true
	_weapon = Weapon.new(Config.weapon(weapon_id))
	_pivot.add_child(_model)
	_frame(Vector3(0, class_data.hitbox_height * 0.52, 0), 2.35, 0.04)
	_angle = PI - 0.55

func _frame(target: Vector3, height: float, pitch: float) -> void:
	var distance := height * 0.5 / tan(deg_to_rad(_camera.fov) * 0.5)
	_camera.position = target + Vector3(0, sin(pitch), cos(pitch)) * distance
	_camera.basis = Basis.looking_at(target - _camera.position)

func _clear() -> void:
	if _model != null:
		_model.queue_free()
	_model = null
	_weapon = null
	_idle = 0.0

func _process(delta: float) -> void:
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS if is_visible_in_tree() else SubViewport.UPDATE_DISABLED
	if not is_visible_in_tree() or _model == null:
		return
	_idle += delta
	if not _dragging:
		# A dinosaur sways to show itself off; a gun goes all the way round.
		_angle += delta * SPIN * (cos(_idle * 0.5) * 0.7 if _weapon != null else 1.0)
	_pivot.rotation.y = _angle
	if _model is DinosaurModel:
		_model.set_pose({"delta": delta, "weapon": _weapon, "yaw": 0.0})

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_dragging = event.pressed
	elif event is InputEventMouseMotion and _dragging:
		_angle += event.relative.x * 0.01
