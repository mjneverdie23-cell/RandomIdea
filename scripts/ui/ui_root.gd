## Owns every screen, and decides who has the mouse and whether the match is running.
##
## Open screens form a stack: only the top one is visible, and closing it returns to the
## one below. Everything else follows from the stack - the mouse is free while it is not
## empty, and the match is paused while the pause menu is somewhere in it.
extends CanvasLayer

@onready var hud: CanvasLayer = $HUD

var shop := ShopUI.new()
var class_select := ClassSelect.new()
var main_menu := MainMenu.new()
var pause_menu := PauseMenu.new()
var settings_menu := SettingsMenu.new()
var armory := Armory.new()
var match_end := MatchEndScreen.new()
var scoreboard := Scoreboard.new()

var player_controller: PlayerController
var _stack: Array[OverlayPanel] = []
var _match_running: bool = false
var _menu_camera: Camera3D

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hud.process_mode = Node.PROCESS_MODE_PAUSABLE
	var layer := CanvasLayer.new()
	layer.name = "Screens"
	layer.layer = 10
	add_child(layer)
	for screen in [scoreboard, main_menu, shop, match_end, pause_menu, class_select, armory, settings_menu]:
		layer.add_child(screen)
		screen.close_requested.connect(pop.bind(screen))

	main_menu.play_pressed.connect(start_match)
	main_menu.quit_pressed.connect(func(): get_tree().quit())
	for menu in [main_menu, pause_menu]:
		menu.class_pressed.connect(push.bind(class_select))
		menu.armory_pressed.connect(push.bind(armory))
		menu.settings_pressed.connect(push.bind(settings_menu))
	pause_menu.restart_pressed.connect(restart_match)
	pause_menu.main_menu_pressed.connect(leave_match)
	shop.class_change_requested.connect(push.bind(class_select))
	match_end.restart_pressed.connect(restart_match)
	match_end.main_menu_pressed.connect(leave_match)
	match_end.result_ready.connect(func():
		_clear_stack()
		push(match_end))

	Events.round_phase_changed.connect(_on_phase_changed)
	hud.set("show_debug", OS.get_cmdline_user_args().has("--debug"))
	push.call_deferred(main_menu)

func bind_player(controller: PlayerController) -> void:
	player_controller = controller
	hud.player_controller = controller
	if not _match_running:
		# The menu opens on whatever the session behind it was set up with.
		var options: Dictionary = Game.session.get_meta("options", {})
		main_menu.mode = Config.mode.id
		main_menu.difficulty = options.get("bot_difficulty", Config.bots.default_difficulty)
	_sync()

# ------------------------------------------------------------ screen stack --
func push(screen: OverlayPanel) -> void:
	if _stack.has(screen):
		return
	if not _stack.is_empty():
		_stack.back().close()
	_stack.append(screen)
	screen.open()
	_sync()

func pop(screen: OverlayPanel) -> void:
	if _stack.is_empty() or _stack.back() != screen:
		return
	_stack.pop_back()
	screen.close()
	if not _stack.is_empty():
		_stack.back().open()
	_sync()

func top() -> OverlayPanel:
	return _stack.back() if not _stack.is_empty() else null

func _clear_stack() -> void:
	for screen in _stack:
		screen.close()
	_stack.clear()
	_sync()

func _sync() -> void:
	var menu_open := not _stack.is_empty()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if menu_open else Input.MOUSE_MODE_CAPTURED
	get_tree().paused = _stack.has(pause_menu)
	hud.visible = _match_running
	if menu_open:
		scoreboard.close()
	if player_controller != null and is_instance_valid(player_controller):
		player_controller.set_input_enabled(not menu_open)
	_place_menu_camera()

# ------------------------------------------------------------------- input --
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_on_escape()
	elif event.is_action_pressed("toggle_shop") and (_stack.is_empty() or top() == shop):
		_toggle_shop()
	elif event.is_action_pressed("scoreboard") and _match_running and _stack.is_empty():
		scoreboard.open()
	elif event.is_action_released("scoreboard"):
		scoreboard.close()
	else:
		return
	get_viewport().set_input_as_handled()

func _on_escape() -> void:
	if _stack.is_empty():
		push(pause_menu)
	elif top() != main_menu and top() != match_end:
		pop(top())

func _toggle_shop() -> void:
	if top() == shop:
		pop(shop)
	elif not Game.is_buy_phase():
		hud.show_banner("Shop closed", "Buying is only possible before the round starts.", UiKit.DANGER, 1.4)
	elif Game.local_player() != null and Game.local_player().health.alive:
		push(shop)

# ------------------------------------------------------------------- match --
## Leaves the main menu and starts playing. Also used by tools/screenshot.gd.
func start_match() -> void:
	if _match_running:
		return
	_match_running = true
	_clear_stack()
	var options: Dictionary = Game.session.get_meta("options", {})
	if main_menu.difficulty == options.get("bot_difficulty", Config.bots.default_difficulty) \
			and main_menu.mode == Config.mode.id:
		Game.session.start()
	else:
		await _rebuild({"bot_difficulty": main_menu.difficulty, "mode": main_menu.mode})

func restart_match() -> void:
	_clear_stack()
	await _rebuild({})

## The session is replaced, so the camera and controller attach to the new player.
func _rebuild(options: Dictionary) -> void:
	var player := Game.local_player()
	if player != null:
		options["player_class"] = player.class_id
	await Game.restart(options)
	get_tree().call_group("match_root", "attach_local_player")
	Settings.apply_to_scene()
	_sync()

func leave_match() -> void:
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().reload_current_scene()

func _on_phase_changed(phase: GameEnums.RoundPhase, _previous, _round: int) -> void:
	if not _match_running:
		return
	if phase == GameEnums.RoundPhase.BUY and _stack.is_empty() and Settings.get_value(&"auto_open_shop"):
		push(shop)
	elif phase == GameEnums.RoundPhase.LIVE and _stack.has(shop):
		# The class picker may be open on top of it; both end with the buy phase.
		_clear_stack()

# --------------------------------------------------------------- backdrop --
## Behind the main menu the camera drifts through the map's showcase view.
func _place_menu_camera() -> void:
	var wanted := not _match_running and not _stack.is_empty() and DisplayServer.get_name() != "headless"
	if wanted and _menu_camera == null:
		_menu_camera = Camera3D.new()
		_menu_camera.fov = 50.0
		_menu_camera.far = 1200.0
		get_parent().add_child(_menu_camera)
		_menu_camera.make_current()
	elif not wanted and _menu_camera != null:
		_menu_camera.queue_free()
		_menu_camera = null
		if player_controller != null and is_instance_valid(player_controller):
			player_controller.camera.make_current()

func _process(_delta: float) -> void:
	if _menu_camera == null or not Game.has_session():
		return
	var map := Game.session.map_definition
	var time := Time.get_ticks_msec() * 0.001
	var drift := Vector3(sin(time * 0.07) * 2.2, sin(time * 0.05) * 0.35, 0)
	_menu_camera.look_at_from_position(map.showcase_eye + drift, map.showcase_target)
