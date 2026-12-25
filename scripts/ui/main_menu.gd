## Title screen: the name, a short list of words, and the canyon behind them.
class_name MainMenu
extends OverlayPanel

signal play_pressed()
signal class_pressed()
signal armory_pressed()
signal settings_pressed()
signal quit_pressed()

const DIFFICULTIES := [&"EASY", &"NORMAL", &"HARD"]

var difficulty: StringName = &"NORMAL"
var mode: StringName = &""
var _class_line: Label
var _tagline: Label
var _modes: TabStrip
var _portrait: TextureRect
var _difficulty_buttons: Dictionary = {}

func build() -> void:
	# The menu sits on the left third and leaves the view open.
	panel.get_parent().visible = false
	backdrop.color = Color.WHITE
	var shade := ShaderMaterial.new()
	shade.shader = Shader.new()
	shade.shader.code = "shader_type canvas_item;\nvoid fragment() { COLOR = vec4(0.035, 0.04, 0.025, mix(0.90, 0.0, smoothstep(0.12, 0.62, UV.x)) + 0.45 * smoothstep(0.80, 1.0, UV.y)); }"
	backdrop.material = shade

	var logo := UiKit.picture(load("res://assets/ui/logo.svg"), Vector2(92, 92))
	var name := UiKit.label("RAPTOR STRIKE", &"Display")
	name.add_theme_constant_override("line_spacing", 0)
	_tagline = UiKit.label("", &"Muted")
	_tagline.add_theme_font_size_override("font_size", 24)
	_modes = TabStrip.new()
	for id in Config.mode_ids:
		_modes.add_tab(id, Config.modes[id].display_name).add_theme_font_size_override("font_size", 26)
	_modes.custom_minimum_size.x = 340
	_modes.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_modes.selected.connect(func(id: StringName):
		mode = id
		_tagline.text = Config.modes[id].description)

	var nav := UiKit.column(2)
	for entry in [["Play", play_pressed], ["Dinosaur", class_pressed], ["Armory", armory_pressed], ["Settings", settings_pressed], ["Quit", quit_pressed]]:
		var target: Signal = entry[1]
		var button := UiKit.button(entry[0], func(): target.emit(), &"NavButton")
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size.x = 340
		nav.add_child(button)

	_portrait = UiKit.picture(null, Vector2(76, 76))
	_class_line = UiKit.label("", &"Heading")
	var levels := UiKit.row(6)
	var group := ButtonGroup.new()
	for level in DIFFICULTIES:
		var button := UiKit.button(String(level).capitalize(), func(): difficulty = level, &"TabButton")
		button.toggle_mode = true
		button.button_group = group
		levels.add_child(button)
		_difficulty_buttons[level] = button
	var setup := UiKit.row(18, [_portrait, UiKit.column(2, [_class_line, UiKit.row(8, [UiKit.label("Bots", &"Muted"), levels])])])

	logo.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	# Menu words are inset to leave room for their highlight, so the rest lines up with the text.
	var column := UiKit.column(6, [_inset(UiKit.column(6, [logo, name, _tagline])), UiKit.spacer(Vector2(0, 14), false),
		_inset(_modes), UiKit.spacer(Vector2(0, 10), false),
		nav, UiKit.spacer(Vector2(0, 16), false), _inset(setup)])
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	column.position.x = 76
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(column)

	var version := UiKit.label("Amber Basin  -  %s" % ProjectSettings.get_setting("application/config/version", "prototype"), &"Muted")
	version.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
	version.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	add_child(version)

func _inset(node: Control) -> Control:
	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 20)
	margin.add_child(node)
	return margin

func refresh() -> void:
	var player := Game.local_player()
	if player != null:
		_portrait.texture = UiKit.class_portrait(player.class_id)
		_class_line.text = "%s, %s" % [player.class_data.display_name, player.class_data.role.to_lower()]
	_modes.select(mode)
	if _difficulty_buttons.has(difficulty):
		_difficulty_buttons[difficulty].set_pressed_no_signal(true)
