## Dev tool: loads the game, waits a moment, and writes a screenshot.
##
##   godot --path . res://tools/screenshot.tscn -- --out shot.png --frames 240
##
## Useful for CI or for checking a UI change without launching the editor.
##
## Fixed viewpoints, all from one run. Each is name:eye:target, in metres:
##
##   godot --path . res://tools/screenshot.tscn -- --out dir/ --shots "mid:0,1.7,-30:0,2,0;a:36,1.7,20:46,1,40"
##
## First-person views, HUD included:
##
##   ... --out dir/ --fp "ak:rifle_ridgeback:hip:-40,0,20:-40,1,40;awp:sniper_longneck:ads:..."
##
## Poses: hip, ads, fire, reload, sprint. Fields: name:weapon:pose:feet:look-at.
extends Node

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path := "user://screenshot.png"
	var frames := 180
	var index := 0
	while index < args.size():
		if args[index] == "--out" and index + 1 < args.size():
			out_path = args[index + 1]
		elif args[index] == "--frames" and index + 1 < args.size():
			frames = int(args[index + 1])
		index += 1

	var game: Node = load("res://scenes/main.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame

	if args.has("--autostart"):
		var ui := game.get_node_or_null("UI")
		if ui != null:
			ui.start_match()
	if args.has("--skip-to-live"):
		await get_tree().process_frame
		Game.session.round_manager.skip_phase()
		for i in 30:
			await get_tree().physics_frame
		Game.session.round_manager.skip_phase()

	if args.has("--freecam"):
		var player_controller = Game.local_player().get_node_or_null("PlayerController")
		if player_controller != null:
			player_controller.toggle_free_camera()
	if args.has("--shop"):
		var ui2 := game.get_node_or_null("UI")
		if ui2 != null:
			ui2.shop.open()

	if args.has("--shots"):
		await _take_shots(args[args.find("--shots") + 1], out_path, game)
		get_tree().quit()
		return

	if args.has("--fp"):
		await _take_first_person(args[args.find("--fp") + 1], out_path, game)
		get_tree().quit()
		return

	for i in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw

	var image := get_viewport().get_texture().get_image()
	var error := image.save_png(out_path)
	print("screenshot: %s (error %d, %dx%d)" % [out_path, error, image.get_width(), image.get_height()])
	get_tree().quit(0 if error == OK else 1)

func _take_shots(spec: String, folder: String, game: Node) -> void:
	var ui := game.get_node_or_null("UI")
	if ui != null:
		ui.queue_free()
	var camera := Camera3D.new()
	camera.fov = 80.0
	camera.far = 1200.0
	add_child(camera)
	for entry in spec.split(";", false):
		var parts := entry.split(":")
		camera.global_position = _vector(parts[1])
		camera.look_at(_vector(parts[2]))
		camera.make_current()
		for i in 5:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, parts[0]])
		print("shot %s: %d draw calls, %d primitives" % [parts[0],
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])

func _take_first_person(spec: String, folder: String, game: Node) -> void:
	game.get_node("UI").start_match()
	Game.session.round_manager.paused = true
	await get_tree().process_frame
	game.get_node("UI").shop.close()
	var player := Game.local_player()
	var controller: PlayerController = game.player_controller
	controller.input_enabled = false
	controller.set_process(false)
	player.visual.set_first_person(true)
	player.name_tag.visible = false
	player.frozen = true
	for brain in Game.session.bots:
		brain.character.global_position += Vector3(0, -80, 0)
	Game.session.bots.clear()
	for entry in spec.split(";", false):
		var parts := entry.split(":")
		player.global_position = _vector(parts[3])
		var aim := _vector(parts[4]) - player.eye_position()
		player.intent.yaw = atan2(-aim.x, -aim.z)
		player.intent.pitch = atan2(aim.y, Vector2(aim.x, aim.z).length())
		player.inventory.clear_weapons()
		var weapon := player.inventory.give_weapon(StringName(parts[1]))
		weapon.equip_remaining = 0.0
		player.intent.aim = parts[2] == "ads"
		player.intent.sprint = parts[2] == "sprint"
		for i in 40:
			await get_tree().physics_frame
			if parts[2] == "sprint":
				player.velocity = Vector3(6, 0, 0)
			controller._update_camera(1.0 / 60.0)
			controller.view_model.update(1.0 / 60.0, player)
			if parts[2] == "reload" and i == 5:
				weapon.ammo_in_mag = 0
				Game.session.combat.start_reload(player)
				weapon.reload_remaining = weapon.data.reload_time * 0.66
				Game.session.set_physics_process(false)
			if parts[2] == "fire" and i == 38:
				Game.session.combat.try_fire(player)
		Game.session.set_physics_process(true)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, parts[0]])
		print("fp %s" % parts[0])

func _vector(text: String) -> Vector3:
	var numbers := text.split_floats(",")
	return Vector3(numbers[0], numbers[1], numbers[2])
