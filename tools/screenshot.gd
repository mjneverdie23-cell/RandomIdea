## Dev tool: loads the game, waits a moment, and writes a screenshot.
##
##   godot --path . res://tools/screenshot.tscn -- --out shot.png --frames 240
##
## Useful for CI or for checking a UI change without launching the editor.
##
## Fixed viewpoints, all from one run. Each is name:eye:target, in metres:
##
##   godot --path . res://tools/screenshot.tscn -- --out dir/ --shots "mid:0,1.7,-30:0,2,0;a:36,1.7,20:46,1,40"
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

func _vector(text: String) -> Vector3:
	var numbers := text.split_floats(",")
	return Vector3(numbers[0], numbers[1], numbers[2])
