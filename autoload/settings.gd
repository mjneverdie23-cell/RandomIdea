## Player preferences: video, audio, controls, gameplay and crosshair.
##
## SCHEMA is the whole settings menu as data. Each entry names its tab, its control
## and its default, so adding an option is one line here plus one line in `_apply()`
## (or a listener on `changed`). The menu in scripts/ui/settings_menu.gd is generated
## from it, and values persist to user://settings.cfg.
##
## Nothing here affects the simulation: gameplay rules live in data/config/.
extends Node

signal changed(key: StringName, value: Variant)
signal bindings_changed()

const CONFIG_PATH := "user://settings.cfg"

const TABS: Array[StringName] = [&"video", &"audio", &"controls", &"gameplay", &"crosshair"]

## type: "toggle" | "slider" (min, max, step, format) | "choice" (options) | "color"
const SCHEMA := {
	# --- video ---------------------------------------------------------------
	&"quality": {"tab": &"video", "group": "Quality", "label": "Quality preset", "type": "choice", "default": 2,
		"options": ["Low", "Medium", "High", "Ultra", "Custom"], "hint": "Sets every option marked with a dot."},
	&"window_mode": {"tab": &"video", "group": "Display", "label": "Window mode", "type": "choice", "default": 0,
		"options": ["Windowed", "Borderless", "Fullscreen"]},
	&"vsync": {"tab": &"video", "group": "Display", "label": "Vertical sync", "type": "toggle", "default": true},
	&"fps_limit": {"tab": &"video", "group": "Display", "label": "Frame rate limit", "type": "choice", "default": 0,
		"options": ["Unlimited", "60", "120", "144", "240"]},
	&"fov": {"tab": &"video", "group": "Display", "label": "Field of view", "type": "slider", "default": 100.0,
		"min": 80.0, "max": 120.0, "step": 1.0, "format": "%d°", "hint": "Horizontal, measured at 16:9."},
	&"brightness": {"tab": &"video", "group": "Display", "label": "Brightness", "type": "slider", "default": 1.0,
		"min": 0.7, "max": 1.5, "step": 0.05, "format": "%.2f"},
	&"render_scale": {"tab": &"video", "group": "Detail", "label": "Render scale", "type": "slider", "default": 1.0,
		"min": 0.5, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0, "preset": [0.7, 0.85, 1.0, 1.0]},
	&"antialiasing": {"tab": &"video", "group": "Detail", "label": "Anti-aliasing", "type": "choice", "default": 2,
		"options": ["Off", "FXAA", "MSAA 2x", "MSAA 4x"], "preset": [0, 1, 2, 3]},
	&"shadows": {"tab": &"video", "group": "Detail", "label": "Shadows", "type": "choice", "default": 2,
		"options": ["Off", "Low", "Medium", "High"], "preset": [1, 1, 2, 3]},
	&"foliage": {"tab": &"video", "group": "Detail", "label": "Foliage density", "type": "slider", "default": 0.8,
		"min": 0.1, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0, "preset": [0.25, 0.5, 0.8, 1.0]},
	&"ssao": {"tab": &"video", "group": "Detail", "label": "Ambient occlusion", "type": "toggle", "default": true,
		"preset": [false, false, true, true]},
	&"glow": {"tab": &"video", "group": "Detail", "label": "Bloom", "type": "toggle", "default": true,
		"preset": [false, true, true, true]},
	&"volumetric_fog": {"tab": &"video", "group": "Detail", "label": "Volumetric mist", "type": "toggle", "default": false,
		"preset": [false, false, false, true]},
	# --- audio ---------------------------------------------------------------
	&"volume_master": {"tab": &"audio", "group": "Volume", "label": "Master", "type": "slider", "default": 0.8,
		"min": 0.0, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"volume_effects": {"tab": &"audio", "group": "Volume", "label": "Weapons and effects", "type": "slider", "default": 1.0,
		"min": 0.0, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"volume_ambience": {"tab": &"audio", "group": "Volume", "label": "Jungle ambience", "type": "slider", "default": 0.6,
		"min": 0.0, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"volume_interface": {"tab": &"audio", "group": "Volume", "label": "Interface and announcer", "type": "slider", "default": 0.8,
		"min": 0.0, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"hit_sounds": {"tab": &"audio", "group": "Feedback", "label": "Hit confirmation sounds", "type": "toggle", "default": true},
	&"mute_unfocused": {"tab": &"audio", "group": "Feedback", "label": "Mute when the window is not focused", "type": "toggle", "default": true},
	# --- controls ------------------------------------------------------------
	&"mouse_sensitivity": {"tab": &"controls", "group": "Mouse", "label": "Sensitivity", "type": "slider", "default": 2.2,
		"min": 0.2, "max": 8.0, "step": 0.05, "format": "%.2f"},
	&"aim_sensitivity": {"tab": &"controls", "group": "Mouse", "label": "Aiming sensitivity", "type": "slider", "default": 0.8,
		"min": 0.2, "max": 2.0, "step": 0.05, "format": "%.2fx", "hint": "Multiplies the sensitivity on top of the zoom."},
	&"invert_y": {"tab": &"controls", "group": "Mouse", "label": "Invert vertical look", "type": "toggle", "default": false},
	&"toggle_aim": {"tab": &"controls", "group": "Behaviour", "label": "Toggle aim", "type": "toggle", "default": false},
	&"toggle_crouch": {"tab": &"controls", "group": "Behaviour", "label": "Toggle crouch", "type": "toggle", "default": false},
	# --- gameplay ------------------------------------------------------------
	&"auto_open_shop": {"tab": &"gameplay", "group": "Match", "label": "Open the shop at round start", "type": "toggle", "default": true},
	&"weapon_sway": {"tab": &"gameplay", "group": "View", "label": "Weapon sway and bob", "type": "slider", "default": 1.0,
		"min": 0.0, "max": 1.0, "step": 0.1, "format": "%d%%", "scale": 100.0},
	&"left_handed": {"tab": &"gameplay", "group": "View", "label": "Left-handed weapon", "type": "toggle", "default": false},
	&"damage_numbers": {"tab": &"gameplay", "group": "Interface", "label": "Damage numbers", "type": "toggle", "default": true},
	&"radar": {"tab": &"gameplay", "group": "Interface", "label": "Radar", "type": "toggle", "default": true},
	&"radar_rotates": {"tab": &"gameplay", "group": "Interface", "label": "Radar turns with you", "type": "toggle", "default": true},
	&"hud_scale": {"tab": &"gameplay", "group": "Interface", "label": "HUD size", "type": "slider", "default": 1.0,
		"min": 0.75, "max": 1.3, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"show_fps": {"tab": &"gameplay", "group": "Interface", "label": "Show frame rate", "type": "toggle", "default": false},
	&"team_colors": {"tab": &"gameplay", "group": "Accessibility", "label": "Team colours", "type": "choice", "default": 0,
		"options": ["Ember / Lagoon", "Yellow / Purple", "Red / Cyan"], "hint": "Alternatives for colour-blind players."},
	# --- crosshair -----------------------------------------------------------
	&"crosshair_style": {"tab": &"crosshair", "group": "Shape", "label": "Style", "type": "choice", "default": 0,
		"options": ["Cross", "Cross and dot", "Dot", "Circle", "T-shape"]},
	&"crosshair_color": {"tab": &"crosshair", "group": "Shape", "label": "Colour", "type": "color", "default": Color("d8f5a2")},
	&"crosshair_size": {"tab": &"crosshair", "group": "Shape", "label": "Length", "type": "slider", "default": 8.0,
		"min": 2.0, "max": 24.0, "step": 1.0, "format": "%d px"},
	&"crosshair_thickness": {"tab": &"crosshair", "group": "Shape", "label": "Thickness", "type": "slider", "default": 2.0,
		"min": 1.0, "max": 6.0, "step": 1.0, "format": "%d px"},
	&"crosshair_gap": {"tab": &"crosshair", "group": "Shape", "label": "Gap", "type": "slider", "default": 5.0,
		"min": 0.0, "max": 20.0, "step": 1.0, "format": "%d px"},
	&"crosshair_opacity": {"tab": &"crosshair", "group": "Shape", "label": "Opacity", "type": "slider", "default": 0.95,
		"min": 0.2, "max": 1.0, "step": 0.05, "format": "%d%%", "scale": 100.0},
	&"crosshair_outline": {"tab": &"crosshair", "group": "Behaviour", "label": "Dark outline", "type": "toggle", "default": true},
	&"crosshair_dynamic": {"tab": &"crosshair", "group": "Behaviour", "label": "Opens with weapon spread", "type": "toggle", "default": true},
}

const CUSTOM_QUALITY := 4
const TEAM_PALETTES := [
	[Color("e07b39"), Color("3f9fd8")],
	[Color("f2c230"), Color("9a6bf0")],
	[Color("e5484d"), Color("35c9d6")],
]

## Actions the player can rebind, in menu order.
const BINDABLE := {
	"Movement": {
		&"move_forward": "Forward", &"move_backward": "Backward", &"move_left": "Left", &"move_right": "Right",
		&"jump": "Jump", &"crouch": "Crouch", &"sprint": "Sprint",
	},
	"Combat": {
		&"fire": "Fire", &"aim": "Aim", &"reload": "Reload", &"throw_grenade": "Throw Frag Egg",
		&"slot_primary": "Primary weapon", &"slot_secondary": "Sidearm", &"slot_melee": "Claws",
		&"ability_primary": "Ability 1", &"ability_secondary": "Ability 2",
	},
	"Match": {
		&"use": "Plant / defuse / pick up", &"drop_bomb": "Drop the bomb", &"toggle_shop": "Buy menu",
		&"scoreboard": "Scoreboard", &"toggle_freecam": "Overhead camera",
	},
}

var _values: Dictionary = {}
var _default_bindings: Dictionary = {}
## Tests point this at a scratch file; an empty string never touches the disk.
var config_path: String = CONFIG_PATH

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for action in bindable_actions():
		_default_bindings[action] = InputMap.action_get_events(action)
	for key in SCHEMA:
		_values[key] = SCHEMA[key]["default"]
	if DisplayServer.get_name() == "headless" or OS.get_cmdline_user_args().has("--default-settings"):
		config_path = ""
	load_from_disk()
	apply_all()
	get_window().focus_entered.connect(func(): _set_muted(false))
	get_window().focus_exited.connect(func(): _set_muted(get_value(&"mute_unfocused")))

# ------------------------------------------------------------------- values --
func get_value(key: StringName) -> Variant:
	return _values[key]

func set_value(key: StringName, value: Variant) -> void:
	if not SCHEMA.has(key):
		push_error("Settings: unknown key '%s'" % key)
		return
	value = _sanitise(key, value)
	if _values[key] == value:
		return
	_values[key] = value
	if key == &"quality" and value != CUSTOM_QUALITY:
		_apply_preset(value)
	elif SCHEMA[key].has("preset") and _values[&"quality"] != CUSTOM_QUALITY:
		_values[&"quality"] = CUSTOM_QUALITY
		changed.emit(&"quality", CUSTOM_QUALITY)
	_apply(key)
	changed.emit(key, value)

func reset_tab(tab: StringName) -> void:
	for key in SCHEMA:
		if SCHEMA[key]["tab"] == tab and key != &"quality":
			set_value(key, SCHEMA[key]["default"])
	if tab == &"video":
		set_value(&"quality", SCHEMA[&"quality"]["default"])
	if tab == &"controls":
		reset_bindings()

func _apply_preset(level: int) -> void:
	for key in SCHEMA:
		if SCHEMA[key].has("preset"):
			_values[key] = SCHEMA[key]["preset"][level]
			_apply(key)
			changed.emit(key, _values[key])

## Whatever is on disk may be hand-edited or from an older version.
func _sanitise(key: StringName, value: Variant) -> Variant:
	var entry: Dictionary = SCHEMA[key]
	match entry["type"]:
		"toggle":
			return bool(value) if value is bool or value is int or value is float else entry["default"]
		"slider":
			if not (value is float or value is int) or is_nan(float(value)):
				return entry["default"]
			return clampf(snappedf(float(value), entry["step"]), entry["min"], entry["max"])
		"choice":
			if not (value is int or value is float):
				return entry["default"]
			return clampi(int(value), 0, entry["options"].size() - 1)
		"color":
			return value if value is Color else entry["default"]
	return entry["default"]

# ---------------------------------------------------------------- key binds --
func bindable_actions() -> Array[StringName]:
	var out: Array[StringName] = []
	for group in BINDABLE:
		for action in BINDABLE[group]:
			out.append(action)
	return out

func binding_text(action: StringName) -> String:
	var events := InputMap.action_get_events(action)
	return event_text(events[0]) if not events.is_empty() else "Unbound"

static func event_text(event: InputEvent) -> String:
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT: return "Left mouse"
			MOUSE_BUTTON_RIGHT: return "Right mouse"
			MOUSE_BUTTON_MIDDLE: return "Middle mouse"
			MOUSE_BUTTON_WHEEL_UP: return "Wheel up"
			MOUSE_BUTTON_WHEEL_DOWN: return "Wheel down"
		return "Mouse %d" % event.button_index
	if event is InputEventKey:
		var code: Key = event.physical_keycode if event.physical_keycode != KEY_NONE else event.keycode
		return OS.get_keycode_string(code)
	return event.as_text()

## Binds `action` to a key or mouse button. An action that already used it is left
## unbound, and returned so the menu can say so.
func rebind(action: StringName, event: InputEvent) -> StringName:
	var clean := _clean_event(event)
	if clean == null:
		return &""
	var displaced := &""
	for other in bindable_actions():
		if other == action:
			continue
		for existing in InputMap.action_get_events(other):
			if existing.is_match(clean, true):
				InputMap.action_erase_event(other, existing)
				displaced = other
	InputMap.action_erase_events(action)
	InputMap.action_add_event(action, clean)
	bindings_changed.emit()
	return displaced

func reset_bindings() -> void:
	for action in _default_bindings:
		InputMap.action_erase_events(action)
		for event in _default_bindings[action]:
			InputMap.action_add_event(action, event)
	bindings_changed.emit()

func _clean_event(event: InputEvent) -> InputEvent:
	if event is InputEventKey:
		var key := InputEventKey.new()
		key.physical_keycode = event.physical_keycode if event.physical_keycode != KEY_NONE else event.keycode
		return key
	if event is InputEventMouseButton:
		var button := InputEventMouseButton.new()
		button.button_index = event.button_index
		return button
	return null

# --------------------------------------------------------------------- disk --
func save_to_disk() -> void:
	if config_path == "":
		return
	var file := ConfigFile.new()
	for key in SCHEMA:
		file.set_value(SCHEMA[key]["tab"], key, _values[key])
	for action in bindable_actions():
		var stored := []
		for event in InputMap.action_get_events(action):
			if event is InputEventKey:
				stored.append(["key", event.physical_keycode if event.physical_keycode != KEY_NONE else event.keycode])
			elif event is InputEventMouseButton:
				stored.append(["mouse", event.button_index])
		file.set_value("bindings", action, stored)
	var error := file.save(config_path)
	if error != OK:
		push_warning("Settings: could not save %s (%s)" % [config_path, error_string(error)])

func load_from_disk() -> void:
	if config_path == "":
		return
	var file := ConfigFile.new()
	if file.load(config_path) != OK:
		return  # first launch
	for key in SCHEMA:
		_values[key] = _sanitise(key, file.get_value(SCHEMA[key]["tab"], key, SCHEMA[key]["default"]))
	for action in bindable_actions():
		var stored = file.get_value("bindings", action, null)
		if not stored is Array:
			continue
		var events: Array[InputEvent] = []
		for entry in stored:
			if not entry is Array or entry.size() != 2 or not entry[1] is int:
				continue
			if entry[0] == "key":
				var key_event := InputEventKey.new()
				key_event.physical_keycode = entry[1]
				events.append(key_event)
			elif entry[0] == "mouse":
				var mouse_event := InputEventMouseButton.new()
				mouse_event.button_index = entry[1]
				events.append(mouse_event)
		# An empty list means the player left it unbound. An unreadable one keeps the default.
		if events.is_empty() and not stored.is_empty():
			continue
		InputMap.action_erase_events(action)
		for event in events:
			InputMap.action_add_event(action, event)

# ----------------------------------------------------------------- applying --
func apply_all() -> void:
	for key in SCHEMA:
		_apply(key)

## Pushes one value into the engine. Settings read live by their consumer (crosshair,
## sensitivity, HUD options) need nothing here.
func _apply(key: StringName) -> void:
	var value = _values[key]
	match key:
		&"volume_master": _set_volume(&"Master", value)
		&"volume_effects": _set_volume(&"Effects", value)
		&"volume_ambience": _set_volume(&"Ambience", value)
		&"volume_interface": _set_volume(&"Interface", value)
	if DisplayServer.get_name() == "headless":
		return
	match key:
		&"window_mode":
			var mode: int = [DisplayServer.WINDOW_MODE_WINDOWED, DisplayServer.WINDOW_MODE_FULLSCREEN,
				DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN][value]
			if DisplayServer.window_get_mode() != mode:
				DisplayServer.window_set_mode(mode)
		&"vsync":
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if value else DisplayServer.VSYNC_DISABLED)
		&"fps_limit":
			Engine.max_fps = [0, 60, 120, 144, 240][value]
		&"render_scale":
			get_viewport().scaling_3d_scale = value
		&"antialiasing":
			get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if value == 1 else Viewport.SCREEN_SPACE_AA_DISABLED
			get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][value]
		&"shadows", &"foliage", &"ssao", &"glow", &"volumetric_fog", &"brightness":
			apply_to_scene()

## World settings live on nodes the match creates, so this runs again when a map loads.
func apply_to_scene() -> void:
	if not is_inside_tree() or DisplayServer.get_name() == "headless":
		return
	var tree := get_tree()
	var world := tree.get_first_node_in_group("world_environment") as WorldEnvironment
	if world != null:
		var environment := world.environment
		if not world.has_meta("base_exposure"):
			world.set_meta("base_exposure", environment.tonemap_exposure)
		environment.tonemap_exposure = world.get_meta("base_exposure") * get_value(&"brightness")
		environment.ssao_enabled = get_value(&"ssao")
		environment.glow_enabled = get_value(&"glow")
		environment.volumetric_fog_enabled = get_value(&"volumetric_fog")
	var shadows: int = get_value(&"shadows")
	for sun: DirectionalLight3D in tree.get_nodes_in_group("sun"):
		sun.shadow_enabled = shadows > 0
		sun.directional_shadow_max_distance = [40.0, 60.0, 90.0, 130.0][shadows]
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if shadows < 3 \
			else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 4096, 4096][shadows], true)
	for instance: MultiMeshInstance3D in tree.get_nodes_in_group("thinnable_foliage"):
		instance.multimesh.visible_instance_count = int(ceilf(instance.multimesh.instance_count * get_value(&"foliage")))

func team_color(team_id: int) -> Color:
	return TEAM_PALETTES[get_value(&"team_colors")][team_id]

## 16:9 horizontal degrees -> the vertical angle Camera3D wants.
func vertical_fov() -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(float(get_value(&"fov"))) * 0.5) * 9.0 / 16.0))

func _set_volume(bus: StringName, linear: float) -> void:
	var index := AudioServer.get_bus_index(bus)
	if index < 0:
		AudioServer.add_bus()
		index = AudioServer.bus_count - 1
		AudioServer.set_bus_name(index, bus)
		AudioServer.set_bus_send(index, &"Master")
	AudioServer.set_bus_volume_db(index, linear_to_db(maxf(linear, 0.0001)))
	AudioServer.set_bus_mute(index, linear <= 0.001)

func _set_muted(muted: bool) -> void:
	AudioServer.set_bus_mute(0, muted or get_value(&"volume_master") <= 0.001)
