## Dev tool: every dinosaur in every pose, on one sheet.
##
##   godot --path . res://tools/pose_gallery.tscn -- --out poses.png [--yaw 30] [--class ASSASSIN]
extends Node3D

const POSES := [
	{"name": "idle", "weapon": &"rifle_ranger"},
	{"name": "run", "weapon": &"smg_swarm", "speed": 5.5, "ticks": 47},
	{"name": "sprint", "weapon": &"rifle_ridgeback", "speed": 7.5, "sprinting": true, "ticks": 55},
	{"name": "crouch aim up", "weapon": &"sniper_longneck", "crouching": true, "pitch": 0.45},
	{"name": "pistol, aim down", "weapon": &"pistol_talon", "pitch": -0.5},
	{"name": "claws", "weapon": &"melee_claws", "speed": 3.0},
	{"name": "dead", "weapon": &"shotgun_maw", "dead": true},
]
const CELL := Vector2(2.35, 2.45)

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var option := func(name: String, fallback: String) -> String:
		return args[args.find(name) + 1] if args.has(name) else fallback
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.44, 0.48, 0.50)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.74, 0.79, 0.86)
	environment.ambient_light_energy = 0.8
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -35, 0)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	add_child(camera)

	var classes: Array = Config.class_ids.duplicate()
	if args.has("--class"):
		classes = [StringName(option.call("--class", ""))]
	for row in classes.size():
		for column in POSES.size():
			var pose: Dictionary = POSES[column]
			var model := DinosaurModel.create(Config.character_class(classes[row]), Settings.team_color(row % 2))
			var holder := Node3D.new()
			add_child(holder)
			holder.position = Vector3((column - (POSES.size() - 1) / 2.0) * CELL.x, -row * CELL.y, 0)
			holder.rotation.y = deg_to_rad(180.0 - float(option.call("--yaw", "35")))
			holder.add_child(model)
			model.always_pose = true
			var weapon := Weapon.new(Config.weapon(pose["weapon"]))
			if pose.get("dead", false):
				model.play_animation(&"death")
			var state := pose.duplicate()
			state["weapon"] = weapon
			state["velocity"] = Vector3(0, 0, -pose.get("speed", 0.0))
			state["delta"] = 1.0 / 60.0
			for i in pose.get("ticks", 60):
				model.set_pose(state)
			var label := Label3D.new()
			label.text = "%s - %s" % [classes[row], pose["name"]]
			label.pixel_size = 0.004
			label.position = holder.position + Vector3(0, -0.22, 1.5)
			add_child(label)
	camera.size = classes.size() * CELL.y
	camera.position = Vector3(0, -(classes.size() - 1) * CELL.y * 0.5 + 1.0, 20)
	for i in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var out: String = option.call("--out", "user://poses.png")
	print("pose_gallery: %s %s" % [out, error_string(get_viewport().get_texture().get_image().save_png(out))])
	get_tree().quit()
