## The settings menu: one tab per entry of Settings.TABS, generated from Settings.SCHEMA.
##
## There is nothing per-option in here. A new line in SCHEMA appears on its tab, with the
## right control, a hint and a working default.
class_name SettingsMenu
extends OverlayPanel

const TAB_NAMES := {&"video": "Video", &"audio": "Audio", &"controls": "Controls", &"gameplay": "Gameplay", &"crosshair": "Crosshair"}
const IDLE_HINT := "Changes apply immediately. Q and E switch tabs."

var tabs: TabStrip
var _list: BoxContainer
var _hint: Label
var _preview: Control
## setting key -> Callable(value) that shows a value on its control
var _setters: Dictionary = {}
var _binding_buttons: Dictionary = {}
var _listening: StringName = &""

func build() -> void:
	title_label.text = "Settings"
	tabs = TabStrip.new()
	for tab in Settings.TABS:
		tabs.add_tab(tab, TAB_NAMES.get(tab, String(tab).capitalize()))
	tabs.selected.connect(_show_tab)
	content.add_child(tabs)

	_preview = _make_preview()
	content.add_child(_preview)
	_list = add_scroll(content, Vector2(860, 470), 4)
	_hint = UiKit.label(IDLE_HINT, &"Muted")
	content.add_child(_hint)

	add_button("Reset this tab", func(): Settings.reset_tab(tabs.current))
	add_footer_spacer()
	add_button("Done", func(): close_requested.emit(), true)
	Settings.changed.connect(_on_setting_changed)
	Settings.bindings_changed.connect(_refresh_bindings)

func refresh() -> void:
	tabs.select(tabs.current if tabs.current != &"" else Settings.TABS[0])

func close() -> void:
	_listening = &""
	if visible:
		Settings.save_to_disk()
	super.close()

func _show_tab(tab: StringName) -> void:
	_listening = &""
	_hint.text = IDLE_HINT
	_setters.clear()
	_binding_buttons.clear()
	UiKit.clear(_list)
	_preview.visible = tab == &"crosshair"
	(_list.get_parent().get_parent() as ScrollContainer).scroll_vertical = 0
	var group := ""
	for key in Settings.SCHEMA:
		var entry: Dictionary = Settings.SCHEMA[key]
		if entry["tab"] != tab:
			continue
		if entry["group"] != group:
			group = entry["group"]
			_add_heading(group)
		_add_row(entry["label"] + ("  •" if entry.has("preset") else ""), _make_control(key, entry), entry.get("hint", ""))
	if tab == &"controls":
		for name in Settings.BINDABLE:
			_add_heading(name)
			for action in Settings.BINDABLE[name]:
				_add_row(Settings.BINDABLE[name][action], _make_binding(action), "Click, then press a key or mouse button. Esc cancels.")

func _add_heading(text: String) -> void:
	if _list.get_child_count() > 0:
		_list.add_child(UiKit.spacer(Vector2(0, 8), false))
	_list.add_child(UiKit.label(text.to_upper(), &"Section"))

func _add_row(text: String, control: Control, hint: String) -> void:
	var name := UiKit.label(text)
	name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row := UiKit.row(16, [name, control])
	row.custom_minimum_size.y = 40
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	control.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if hint != "":
		row.mouse_entered.connect(func():
			if _listening == &"":
				_hint.text = hint)
	_list.add_child(row)

# ---------------------------------------------------------------- controls --
func _make_control(key: StringName, entry: Dictionary) -> Control:
	var control: Control
	match entry["type"]:
		"toggle": control = _make_toggle(key)
		"slider": control = _make_slider(key, entry)
		"choice": control = _make_choice(key, entry)
		"color": control = _make_color(key)
	_setters[key].call(Settings.get_value(key))
	return control

func _make_toggle(key: StringName) -> Control:
	var toggle := CheckButton.new()
	toggle.toggled.connect(func(on: bool): Settings.set_value(key, on))
	UiKit.add_sounds(toggle)
	_setters[key] = func(value): toggle.set_pressed_no_signal(value)
	return toggle

func _make_slider(key: StringName, entry: Dictionary) -> Control:
	var slider := HSlider.new()
	slider.min_value = entry["min"]
	slider.max_value = entry["max"]
	slider.step = entry["step"]
	slider.custom_minimum_size.x = 260
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	# The wheel scrolls the list; it must not quietly change values on the way past.
	slider.scrollable = false
	var number := UiKit.label()
	number.custom_minimum_size.x = 74
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	slider.value_changed.connect(func(value: float): Settings.set_value(key, value))
	_setters[key] = func(value):
		slider.set_value_no_signal(value)
		number.text = entry["format"] % (value * entry.get("scale", 1.0))
	return UiKit.row(8, [slider, number])

func _make_choice(key: StringName, entry: Dictionary) -> Control:
	var options: Array = entry["options"]
	var shown := UiKit.label()
	shown.custom_minimum_size.x = 190
	shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	# "Custom" is where the preset lands by itself, so the arrows skip it.
	var selectable := options.size() - (1 if options.back() == "Custom" else 0)
	var move := func(direction: int):
		var index: int = Settings.get_value(key)
		if index >= selectable:
			index = selectable if direction < 0 else -1
		Settings.set_value(key, posmod(index + direction, selectable))
	_setters[key] = func(value): shown.text = str(options[value])
	return UiKit.row(4, [_arrow("chevron_left", move.bind(-1)), shown, _arrow("chevron_right", move.bind(1))])

func _arrow(icon: StringName, action: Callable) -> Button:
	var button := UiKit.button("", action)
	button.icon = UiKit.icon(icon)
	button.expand_icon = true
	button.custom_minimum_size = Vector2(44, 34)
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return button

func _make_color(key: StringName) -> Control:
	var swatches := UiKit.row(8)
	var outlines := {}
	for color in [Color("d8f5a2"), Color("ffffff"), Color("00f0ff"), Color("ffe14d"), Color("ff5ad1"), Color("ff4d3d"), Color("4dff62")]:
		var swatch := UiKit.button("", func(): Settings.set_value(key, color), &"CardButton")
		swatch.custom_minimum_size = Vector2(38, 30)
		swatch.toggle_mode = true
		var fill := ColorRect.new()
		fill.color = color
		fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fill.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		swatch.add_child(fill)
		outlines[color] = swatch
		swatches.add_child(swatch)
	_setters[key] = func(value: Color):
		for color in outlines:
			outlines[color].set_pressed_no_signal(color.is_equal_approx(value))
	return swatches

func _make_preview() -> Control:
	var well := PanelContainer.new()
	well.theme_type_variation = &"Well"
	well.custom_minimum_size = Vector2(0, 130)
	var backgrounds := UiKit.row(0)
	backgrounds.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for color in [Color("8f7a58"), Color("3c5230"), Color("93abbd")]:
		var patch := ColorRect.new()
		patch.color = color
		patch.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var crosshair := Crosshair.new()
		crosshair.preview = true
		crosshair.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		patch.add_child(crosshair)
		backgrounds.add_child(patch)
	well.add_child(backgrounds)
	return well

func _on_setting_changed(key: StringName, value: Variant) -> void:
	if _setters.has(key):
		_setters[key].call(value)

# ---------------------------------------------------------------- bindings --
func _make_binding(action: StringName) -> Control:
	var button := UiKit.button(Settings.binding_text(action), _listen.bind(action))
	button.custom_minimum_size.x = 190
	# Space and Enter must be bindable, so the button cannot react to them itself.
	button.focus_mode = Control.FOCUS_NONE
	_binding_buttons[action] = button
	return button

func _listen(action: StringName) -> void:
	_refresh_bindings()
	_listening = action
	_binding_buttons[action].text = "Press a key..."
	_hint.text = "Press a key or mouse button. Esc cancels."

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if _listening == &"":
		if event is InputEventKey and event.pressed and not event.echo:
			if event.physical_keycode == KEY_Q or event.physical_keycode == KEY_E:
				tabs.step(-1 if event.physical_keycode == KEY_Q else 1)
				get_viewport().set_input_as_handled()
		return
	var is_button: bool = event is InputEventMouseButton and event.pressed
	if not is_button and not (event is InputEventKey and event.pressed and not event.echo):
		return
	get_viewport().set_input_as_handled()
	var action := _listening
	_listening = &""
	if event is InputEventKey and event.physical_keycode == KEY_ESCAPE:
		_hint.text = IDLE_HINT
		_refresh_bindings()
		return
	var displaced := Settings.rebind(action, event)
	_hint.text = "%s is now %s." % [_action_name(action), Settings.binding_text(action)]
	if displaced != &"":
		_hint.text += " %s lost that key and needs a new one." % _action_name(displaced)

func _refresh_bindings() -> void:
	for action in _binding_buttons:
		var button: Button = _binding_buttons[action]
		button.text = Settings.binding_text(action)
		button.modulate = UiKit.DANGER if button.text == "Unbound" else Color.WHITE

func _action_name(action: StringName) -> String:
	for group in Settings.BINDABLE:
		if Settings.BINDABLE[group].has(action):
			return Settings.BINDABLE[group][action]
	return String(action)
