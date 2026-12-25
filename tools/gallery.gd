## Dev tool: lays out models on a turntable grid and writes a contact sheet.
##
##   godot --path . res://tools/gallery.tscn -- --dir props --out props.png [--cell 5] [--yaw 35]
extends Node3D

func _ready() -> void:
	var options := {"dir": "props", "out": "user://gallery.png", "cell": "5", "yaw": "35", "only": "", "pitch": "-24", "cols": "0"}
	var args := OS.get_cmdline_user_args()
	for i in range(0, args.size() - 1):
		if args[i].begins_with("--"):
			options[args[i].substr(2)] = args[i + 1]
	var folder := "res://assets/models/%s" % options["dir"]
	var names: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(".glb") and (options["only"] == "" or file.get_basename() in options["only"].split(",")):
			names.append(file.get_basename())
	var cell := float(options["cell"])
	var columns := int(options["cols"]) if int(options["cols"]) > 0 else int(ceil(sqrt(names.size() * 1.7)))
	var rows := int(ceil(float(names.size()) / columns))

	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.42, 0.47, 0.52)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.72, 0.78, 0.86)
	environment.ambient_light_energy = 0.75
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -38, 0)
	sun.light_energy = 1.5
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = cell * 14.0
	add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	add_child(camera)

	var camera_basis := Basis.from_euler(Vector3(deg_to_rad(float(options["pitch"])), 0, 0))
	for i in names.size():
		var model: Node3D = load("%s/%s.glb" % [folder, names[i]]).instantiate()
		MaterialLibrary.apply(model)
		var holder := Node3D.new()
		add_child(holder)
		var column := i % columns
		var row := i / columns
		holder.position = camera_basis * Vector3((column - (columns - 1) / 2.0) * cell, -(row - (rows - 1) / 2.0) * cell, 0)
		holder.rotation.y = deg_to_rad(float(options["yaw"]))
		holder.add_child(model)
		var bounds := AABB()
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			bounds = bounds.merge(mesh.get_aabb()) if bounds.size != Vector3.ZERO else mesh.get_aabb()
		var fit := cell * 0.82 / maxf(bounds.size.length() * 0.8, 0.001)
		model.scale = Vector3.ONE * fit
		model.position = -bounds.get_center() * fit
		var label := Label3D.new()
		label.text = names[i]
		label.pixel_size = cell * 0.0016
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.position = holder.position + camera_basis * Vector3(0, -cell * 0.45, cell * 0.6)
		add_child(label)
	camera.size = rows * cell * 1.02
	camera.position = camera_basis * Vector3(0, 0, cell * 14.0)
	camera.basis = camera_basis
	camera.far = cell * 40.0
	for i in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	print("gallery: ", get_viewport().get_texture().get_image().save_png(options["out"]))
	get_tree().quit()
