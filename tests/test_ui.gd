## Drives the real game scene through its menus.
extends TestCase

var game: Node
var ui: Node

func _open_game() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	add_child(game)
	ui = game.get_node("UI")
	await get_tree().process_frame
	await get_tree().process_frame

func _close_game() -> void:
	get_tree().paused = false
	game.queue_free()
	await get_tree().process_frame
	Config.set_mode(Config.mode_ids[0])

func _start() -> void:
	ui.start_match()
	await get_tree().process_frame

func _press(key: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.keycode = key
		event.pressed = pressed
		Input.parse_input_event(event)
		Input.flush_buffered_events()
		await get_tree().process_frame

func _buttons(root: Node) -> Array:
	return root.find_children("*", "BaseButton", true, false)

func _click(root: Node, text: String) -> bool:
	for button in _buttons(root):
		if button is Button and button.text == text and button.is_visible_in_tree():
			button.pressed.emit()
			return true
	check(false, "there is a '%s' button" % text)
	return false

func test_the_game_opens_on_the_main_menu_and_starts_from_it() -> void:
	await _open_game()
	check_equal(ui.top(), ui.main_menu, "the main menu is showing")
	check(not ui.hud.visible, "the HUD is not")
	check(not ui.player_controller.input_enabled, "the player cannot move yet")
	_click(ui.main_menu, "Play")
	await get_tree().process_frame
	check_equal(ui.top(), null, "every menu closed")
	check(ui.hud.visible, "the HUD appeared")
	check(ui.player_controller.input_enabled, "the player can move")
	await _close_game()

func test_choosing_a_difficulty_reaches_the_bots() -> void:
	await _open_game()
	_click(ui.main_menu, "Hard")
	_click(ui.main_menu, "Play")
	for i in 4:
		await get_tree().process_frame
	check_almost(Game.session.bots[0].tuning.aim_error, Config.bots.with_difficulty(&"HARD").aim_error, 0.001, "bots play on hard")
	check(ui.player_controller.input_enabled, "and the player controls the new character")
	check_equal(ui.player_controller.character, Game.local_player(), "which is the one in the new session")
	await _close_game()

func test_settings_show_a_control_for_every_option() -> void:
	await _open_game()
	_click(ui.main_menu, "Settings")
	var menu: SettingsMenu = ui.settings_menu
	check_equal(ui.top(), menu, "settings opened")
	for tab in Settings.TABS:
		menu.tabs.select(tab)
		for key in Settings.SCHEMA:
			if Settings.SCHEMA[key]["tab"] == tab:
				check(menu._setters.has(key), "%s is on the %s tab" % [key, tab])
		var lit := menu.tabs.get_children().filter(func(button): return button.button_pressed)
		check_equal(lit.size(), 1, "one tab is highlighted on %s" % tab)
	menu.tabs.select(&"controls")
	for action in Settings.bindable_actions():
		check(menu._binding_buttons.has(action), "%s can be rebound" % action)
	await _press(KEY_ESCAPE)
	check_equal(ui.top(), ui.main_menu, "Esc goes back to the main menu")
	await _close_game()

func test_rebinding_from_the_menu() -> void:
	await _open_game()
	ui.push(ui.settings_menu)
	ui.settings_menu.tabs.select(&"controls")
	ui.settings_menu._listen(&"jump")
	await _press(KEY_ESCAPE)
	check_equal(Settings.binding_text(&"jump"), "Space", "Esc cancels")
	check_equal(ui.top(), ui.settings_menu, "without closing the menu")
	ui.settings_menu._listen(&"jump")
	await _press(KEY_J)
	check_equal(Settings.binding_text(&"jump"), "J", "a key press binds")
	Settings.reset_bindings()
	await _close_game()

func test_buying_with_the_menu() -> void:
	await _open_game()
	await _start()
	Game.session.round_manager.skip_phase()
	await advance_until(Game.session, func(): return ui.top() == ui.shop, 5.0)
	check_equal(ui.top(), ui.shop, "the shop opens with the buy phase")
	check(not ui.player_controller.input_enabled, "and holds the player still")
	var player := Game.local_player()
	player.money = 8000
	ui.shop.refresh()
	ui.shop.tabs.select(&"Rifles")
	await _press(KEY_1)
	var primary := player.inventory.weapon_in(GameEnums.WeaponSlot.PRIMARY)
	check(primary != null, "pressing 1 buys the first rifle")
	check_equal(player.money, 8000 - primary.data.price, "for its price")
	await _press(KEY_1)
	check(ui.shop._message.text.contains("already owned"), "buying it again explains itself")
	_click(ui.shop, "Close")
	check_equal(ui.top(), null, "the button closes the shop")
	check(ui.player_controller.input_enabled, "and gives control back")
	await _close_game()

func test_changing_dinosaur_from_the_shop() -> void:
	await _open_game()
	await _start()
	Game.session.round_manager.skip_phase()
	await advance_until(Game.session, func(): return ui.top() == ui.shop, 5.0)
	_click(ui.shop, "Change dinosaur")
	check_equal(ui.top(), ui.class_select, "the picker is on top")
	ui.class_select._choose(&"BRUISER")
	_click(ui.class_select, "Play as Rex")
	check_equal(Game.local_player().class_id, &"BRUISER", "the class changed")
	check_equal(ui.top(), ui.shop, "and the shop is back")
	Game.session.round_manager.skip_phase()
	await get_tree().process_frame
	check_equal(ui.top(), null, "the round going live closes everything")
	check(ui.player_controller.input_enabled, "with the player in control")
	await _close_game()

func test_escape_pauses_and_resumes() -> void:
	await _open_game()
	await _start()
	await _press(KEY_ESCAPE)
	check_equal(ui.top(), ui.pause_menu, "Esc opens the pause menu")
	check(get_tree().paused, "the match is paused")
	var clock := Game.session.elapsed
	for i in 10:
		await get_tree().physics_frame
	check_equal(Game.session.elapsed, clock, "no time passes")
	_click(ui.pause_menu, "Settings")
	check(get_tree().paused, "still paused inside settings")
	await _press(KEY_ESCAPE)
	await _press(KEY_ESCAPE)
	check_equal(ui.top(), null, "Esc twice is back in the game")
	check(not get_tree().paused, "which is running again")
	await _close_game()

func test_the_interface_survives_a_restart() -> void:
	await _open_game()
	await _start()
	await ui.restart_match()
	var fed: int = ui.hud.kill_feed.get_child_count()
	var player := Game.local_player()
	Game.session.combat.apply_damage(player, null, 9999.0, &"fall")
	check_equal(ui.hud.kill_feed.get_child_count(), fed + 1, "the kill feed still listens")
	check_equal(ui.hud.player_controller.character, player, "the HUD follows the new player")
	await _close_game()

func test_the_result_screen() -> void:
	await _open_game()
	await _start()
	Events.match_ended.emit(GameEnums.Team.TEAM_TWO, "ROUNDS_REACHED", {0: 5, 1: 13})
	check_equal(ui.top(), ui.match_end, "the result is showing")
	check_equal(ui.match_end.title_label.text, "Defeat", "from the player's point of view")
	await _press(KEY_ESCAPE)
	check_equal(ui.top(), ui.match_end, "and cannot be dismissed by accident")
	await _close_game()

func test_the_hud_follows_whoever_you_are_watching() -> void:
	await _open_game()
	await _start()
	var player := Game.local_player()
	Game.session.round_manager.paused = true
	var mate: Character = null
	for character in Game.session.characters:
		if character == player:
			continue
		if mate == null and character.team_id == player.team_id:
			mate = character
		else:
			character.health.alive = false
	place(mate, 42, 32)
	Game.session.combat.combat_enabled = true
	Game.session.combat.apply_damage(player, null, 9999.0, &"fall")
	for i in 3:
		await get_tree().process_frame
	check_equal(ui.hud.radar.focus, mate, "the radar is centred on the team-mate")
	check_equal(ui.hud.area_label.text, "A Site", "the place name is theirs")
	await _close_game()

func test_playing_a_duel_from_the_main_menu() -> void:
	await _open_game()
	check_equal(ui.main_menu.mode, &"PVP", "5v5 is selected at first")
	Game.session.set_local_player_class(&"ASSASSIN")
	_click(ui.main_menu, "Solo 1v1")
	_click(ui.main_menu, "Play")
	for i in 4:
		await get_tree().process_frame
	check_equal(Game.session.characters.size(), 2, "one opponent")
	check_equal(Game.local_player().class_id, &"ASSASSIN", "the chosen dinosaur is kept")
	check_equal(ui.player_controller.character, Game.local_player(), "the player controls the new character")
	Game.session.round_manager.skip_phase()
	await get_tree().process_frame
	await get_tree().process_frame
	check(ui.hud.get_node("%Objective").text.contains("Site A this round"), "the HUD says where")
	check(ui.shop.subtitle_label.text.contains("Site A"), "and so does the buy menu")
	await ui.restart_match()
	check_equal(Game.session.characters.size(), 2, "a restart keeps the mode")
	await _close_game()
