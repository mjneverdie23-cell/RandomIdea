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
## A live bot match seen by a spectator, one picture every few seconds:
##
##   ... --out dir/ --watch 8
##
## Every menu, one picture each:
##
##   ... --out dir/ --screens menus     (or: match, solo)
##
## First-person views, HUD included:
##
##   ... --out dir/ --fp "ak:rifle_ridgeback:hip:-40,0,20:-40,1,40;awp:sniper_longneck:ads:..."
##
## Poses: hip, ads, fire, reload, sprint, and "battle" (players from both teams in view). Fields: name:weapon:pose:feet:look-at.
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
			ui2.push(ui2.shop)

	if args.has("--screens"):
		await _take_screens(args[args.find("--screens") + 1], out_path, game)
		get_tree().quit()
		return

	if args.has("--watch"):
		await _watch_match(int(args[args.find("--watch") + 1]), out_path, game)
		get_tree().quit()
		return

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

func _watch_match(count: int, folder: String, game: Node) -> void:
	var ui := game.get_node("UI")
	RenderingServer.render_loop_enabled = false
	ui.start_match()
	await get_tree().process_frame
	Game.session.round_manager.skip_phase()
	for i in 12:
		await get_tree().physics_frame
	Game.session.round_manager.skip_phase()
	await get_tree().physics_frame
	Game.session.combat.apply_damage(Game.local_player(), null, 9999.0, &"fall")
	for i in count:
		var until := Game.session.elapsed + (9.0 if i == 0 else 2.5)
		# Nothing is drawn in between, so the match runs at full speed.
		RenderingServer.render_loop_enabled = false
		while Game.session.elapsed < until:
			await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		for frame in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/live%d.png" % [folder, i])
		print("live %d at %.0f s, phase %s" % [i, Game.session.elapsed, GameEnums.RoundPhase.keys()[Game.session.round_manager.phase]])

## One picture of every menu, written to the --out folder.
func _take_screens(which: String, folder: String, game: Node) -> void:
	var ui := game.get_node("UI")
	# The world is only a backdrop here, so it is drawn small to save time.
	get_viewport().scaling_3d_scale = 0.4
	for sun: DirectionalLight3D in get_tree().get_nodes_in_group("sun"):
		sun.shadow_enabled = false
	var snap := func(name: String):
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, name])
		print("screen %s" % name)
	if which == "match":
		await _take_match_screens(ui, snap)
		return
	if which == "solo":
		await _take_solo_screens(ui, snap)
		return
	await snap.call("ui_main")
	ui.push(ui.class_select)
	await snap.call("ui_class")
	ui.pop(ui.class_select)
	ui.push(ui.armory)
	await snap.call("ui_armory")
	ui.pop(ui.armory)
	ui.push(ui.settings_menu)
	for tab in Settings.TABS:
		ui.settings_menu.tabs.select(tab)
		await snap.call("ui_settings_%s" % tab)

func _take_match_screens(ui: Node, snap: Callable) -> void:
	ui.start_match()
	await get_tree().process_frame
	Game.session.round_manager.skip_phase()
	for i in 20:
		await get_tree().physics_frame
	Game.local_player().money = 5200
	ui.shop.refresh()
	for tab in [&"Sidearms", &"Rifles", &"Gear"]:
		ui.shop.tabs.select(tab)
		await snap.call("ui_shop_%s" % String(tab).to_lower())
	ui._clear_stack()
	ui.scoreboard.open()
	await snap.call("ui_scoreboard")
	ui.scoreboard.close()
	ui._on_escape()
	await snap.call("ui_pause")
	ui._clear_stack()
	Events.match_ended.emit(0, "ROUNDS_REACHED", {0: 8, 1: 5})
	await snap.call("ui_match_end")

## The 1v1 mode, chosen in the menu like a player would.
func _take_solo_screens(ui: Node, snap: Callable) -> void:
	ui.main_menu._modes.select(&"SOLO")
	await snap.call("solo_menu")
	await ui.start_match()
	Game.session.round_manager.skip_phase()
	for i in 20:
		await get_tree().physics_frame
	await snap.call("solo_buy")
	ui._clear_stack()
	ui.scoreboard.open()
	await snap.call("solo_scoreboard")
	ui.scoreboard.close()
	Game.session.round_manager.skip_phase()
	for i in 90:
		await get_tree().physics_frame
	await snap.call("solo_live")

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
	game.get_node("UI")._clear_stack()
	var player := Game.local_player()
	var controller: PlayerController = game.player_controller
	controller.input_enabled = false
	controller.set_process(false)
	player.visual.set_first_person(true)
	player.name_tag.visible = false
	player.frozen = true
	var actors: Array = Game.session.bots.map(func(brain): return brain.character)
	Game.session.bots.clear()
	for entry in spec.split(";", false):
		var parts := entry.split(":")
		player.global_position = _vector(parts[3])
		var aim := _vector(parts[4]) - player.eye_position()
		player.intent.yaw = atan2(-aim.x, -aim.z)
		player.intent.pitch = atan2(aim.y, Vector2(aim.x, aim.z).length())
		for i in actors.size():
			var actor: Character = actors[i]
			actor.global_position = Vector3(i * 3, -80, 0)
			if parts[2] == "battle":
				var forward := Vector3(-sin(player.intent.yaw), 0, -cos(player.intent.yaw))
				var side := Vector3(-forward.z, 0, forward.x)
				var ally := actor.team_id == player.team_id
				actor.global_position = player.global_position + forward * ((4.5 if ally else 8.5) + (i % 4) * 1.6) + side * ((i % 4) * 2.0 - 3.4)
				actor.intent.yaw = player.intent.yaw + (0.4 if ally else PI + 0.2 * (i % 3 - 1))
				actor.intent.crouch = i % 4 == 2
				actor.inventory.give_weapon([&"rifle_ridgeback", &"shotgun_maw", &"smg_hornet", &"sniper_longneck", &"lmg_thunder"][i % 5])
				if not ally:
					actor.reveal_until(Game.session.elapsed + 60.0 if i % 2 == 0 else 0.0)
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
			if parts[2] == "battle" and i == 36:
				var enemies := actors.filter(func(a): return a.team_id != player.team_id)
				Game.session.combat.apply_damage(enemies[0], player, 34.0, &"rifle_ranger", GameEnums.HitZone.HEAD, true)
				Game.session.combat.apply_damage(enemies[3], player, 500.0, &"sniper_longneck", GameEnums.HitZone.HEAD, true)
				Game.session.combat.apply_damage(player, enemies[1], 45.0, &"shotgun_maw")
				Game.session.combat.apply_damage(enemies[4], actors[0], 500.0, &"rifle_ridgeback")
			if parts[2] in ["fire", "battle"] and i == 38:
				Game.session.combat.try_fire(player)
		Game.session.set_physics_process(true)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, parts[0]])
		print("fp %s" % parts[0])

func _vector(text: String) -> Vector3:
	var numbers := text.split_floats(",")
	return Vector3(numbers[0], numbers[1], numbers[2])
