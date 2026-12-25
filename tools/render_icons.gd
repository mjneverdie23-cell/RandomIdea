## Photographs every weapon and dinosaur for the interface.
##
##   godot --path . res://tools/render_icons.tscn
##
## Run it after changing a model. Writes assets/ui/weapons/ and assets/ui/classes/.
extends Node

var _viewport := SubViewport.new()
var _camera := Camera3D.new()

func _ready() -> void:
	_viewport.own_world_3d = true
	_viewport.transparent_bg = true
	_viewport.msaa_3d = Viewport.MSAA_4X
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_viewport)
	ModelStage.light(_viewport, true)
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_viewport.add_child(_camera)

	for id in Config.weapons:
		var data: WeaponData = Config.weapon(id)
		if WeaponModel.has_art(data):
			await _shoot_item(WeaponModel.create(data), id)
	await _shoot_item(MaterialLibrary.apply(load("res://assets/models/weapons/frag_egg.glb").instantiate()), &"eq_frag", 160)
	for id in Config.class_ids:
		await _shoot_class(Config.character_class(id))
	print("render_icons: done")
	get_tree().quit()

func _shoot_item(model: Node3D, id: StringName, width: int = 420) -> void:
	_viewport.size = Vector2i(1024, 512)
	var bounds := ModelStage.bounds_of(model)
	_camera.size = maxf(bounds.size.y, bounds.size.z * 0.5) * 1.12
	_camera.position = bounds.get_center() + Vector3(2, 0, 0)
	_camera.rotation = Vector3(0, PI * 0.5, 0)
	var image := await _capture(model)
	image = image.get_region(image.get_used_rect())
	image.resize(width, maxi(1, int(float(width) * image.get_height() / image.get_width())), Image.INTERPOLATE_LANCZOS)
	image.save_webp("res://assets/ui/weapons/%s.webp" % id, true, 0.9)

func _shoot_class(data: CharacterClassData) -> void:
	_viewport.size = Vector2i(640, 640)
	var model := DinosaurModel.create(data, Color(0.30, 0.29, 0.25))
	model.always_pose = true
	var height := data.hitbox_height
	_camera.size = 0.72
	var target := Vector3(0, height * 0.885, -0.12)
	_camera.position = target + Vector3(-1.5, 0.32, -2.1)
	_camera.basis = Basis.looking_at(target - _camera.position)
	for i in 30:
		if i == 0:
			_viewport.add_child(model)
		model.set_pose({"delta": 1.0 / 60.0, "weapon": null, "yaw": 0.0})
	var image := await _capture(model)
	image.resize(256, 256, Image.INTERPOLATE_LANCZOS)
	image.save_webp("res://assets/ui/classes/%s.webp" % data.id, true, 0.92)

func _capture(model: Node3D) -> Image:
	if model.get_parent() == null:
		_viewport.add_child(model)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := _viewport.get_texture().get_image()
	model.queue_free()
	return image
