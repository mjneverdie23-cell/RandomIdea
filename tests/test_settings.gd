## Preferences: validation, presets, key bindings and the file on disk.
extends TestCase

const FILE := "user://test_settings.cfg"

func _restore() -> void:
	Settings.config_path = ""
	for tab in Settings.TABS:
		Settings.reset_tab(tab)
	if FileAccess.file_exists(FILE):
		DirAccess.remove_absolute(FILE)

func test_every_entry_is_complete_and_its_default_is_legal() -> void:
	for key in Settings.SCHEMA:
		var entry: Dictionary = Settings.SCHEMA[key]
		check(entry["tab"] in Settings.TABS, "%s is on a real tab" % key)
		check(entry["type"] in ["toggle", "slider", "choice", "color"], "%s has a known control" % key)
		check(entry["label"] != "" and entry["group"] != "", "%s is labelled" % key)
		var kept = Settings._sanitise(key, entry["default"])
		check(is_equal_approx(kept, entry["default"]) if entry["type"] == "slider" else kept == entry["default"], "%s accepts its own default" % key)
	for action in Settings.bindable_actions():
		check(InputMap.has_action(action), "%s is a real action" % action)
		check(Settings.binding_text(action) != "Unbound", "%s starts with a key" % action)

func test_bad_values_are_repaired() -> void:
	Settings.set_value(&"fov", 9000.0)
	check_equal(Settings.get_value(&"fov"), 120.0, "too large is clamped")
	Settings.set_value(&"fov", "wide")
	check_equal(Settings.get_value(&"fov"), 100.0, "nonsense becomes the default")
	Settings.set_value(&"fov", NAN)
	check_equal(Settings.get_value(&"fov"), 100.0, "so does not-a-number")
	Settings.set_value(&"team_colors", 77)
	check_equal(Settings.get_value(&"team_colors"), 2, "a choice stays in the list")
	_restore()

func test_quality_presets_move_the_marked_options() -> void:
	Settings.set_value(&"quality", 0)
	check_equal(Settings.get_value(&"ssao"), false, "low turns occlusion off")
	Settings.set_value(&"quality", 3)
	check_equal(Settings.get_value(&"ssao"), true, "ultra turns it on")
	check_equal(Settings.get_value(&"quality"), 3, "picking a preset does not count as customising")
	Settings.set_value(&"shadows", 1)
	check_equal(Settings.get_value(&"quality"), Settings.CUSTOM_QUALITY, "changing one option does")
	_restore()

func test_rebinding_takes_the_key_from_its_old_action() -> void:
	var press := InputEventKey.new()
	press.physical_keycode = KEY_R
	check_equal(Settings.rebind(&"jump", press), &"reload", "reload is reported as displaced")
	check_equal(Settings.binding_text(&"jump"), "R", "jump has the key")
	check_equal(Settings.binding_text(&"reload"), "Unbound", "reload does not")
	check(InputMap.event_is_action(press, &"jump"), "the engine agrees")
	_restore()
	check_equal(Settings.binding_text(&"reload"), "R", "reset restores it")

func test_settings_survive_a_restart() -> void:
	Settings.config_path = FILE
	Settings.set_value(&"fov", 111.0)
	Settings.set_value(&"crosshair_color", Color("00f0ff"))
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_XBUTTON1
	Settings.rebind(&"throw_grenade", click)
	Settings.save_to_disk()
	Settings.config_path = ""
	for tab in Settings.TABS:
		Settings.reset_tab(tab)
	check_equal(Settings.get_value(&"fov"), 100.0, "back to the default first")
	Settings.config_path = FILE
	Settings.load_from_disk()
	check_equal(Settings.get_value(&"fov"), 111.0, "the slider came back")
	check_equal(Settings.get_value(&"crosshair_color"), Color("00f0ff"), "the colour came back")
	check_equal(Settings.binding_text(&"throw_grenade"), Settings.event_text(click), "the binding came back")
	_restore()

func test_a_damaged_file_is_harmless() -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	file.store_string("[video]\nfov=\"sideways\"\nshadows=-4\n[bindings]\njump=[[\"key\"], 7, [\"mouse\", \"left\"]]\nfire=3\n")
	file.close()
	Settings.config_path = FILE
	Settings.load_from_disk()
	check_equal(Settings.get_value(&"fov"), 100.0, "a bad slider value becomes the default")
	check_equal(Settings.get_value(&"shadows"), 0, "a bad choice is clamped")
	check(Settings.binding_text(&"fire") != "Unbound", "a bad binding leaves the default alone")
	check(Settings.binding_text(&"jump") != "Unbound", "even when the list itself looks right")
	_restore()
