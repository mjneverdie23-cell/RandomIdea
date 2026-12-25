## Writes assets/ui/theme.tres, the look of every menu and the HUD.
##
##   godot --headless --path . --script res://tools/generate_theme.gd
##
## You can also just open theme.tres in the editor. Running this again overwrites it.
extends SceneTree

const FONT := "res://assets/ui/fonts/BarlowCondensed-%d.woff2"
const AMBER := Color("f2a63b")
const BONE := Color("f1e9d6")
const MUTED := Color("b0a992")
const MOSS := Color("8fc46a")
const INK := Color("14150f")
const PANEL := Color(0.075, 0.082, 0.062, 0.94)

var _theme := Theme.new()

func _init() -> void:
	_theme.default_font = load(FONT % 500)
	_theme.default_font_size = 20
	_labels()
	_panels()
	_buttons()
	_inputs()
	print("generate_theme: ", error_string(ResourceSaver.save(_theme, "res://assets/ui/theme.tres")))
	quit()

func _labels() -> void:
	_theme.set_color("font_color", "Label", BONE)
	_theme.set_constant("line_spacing", "Label", 1)
	_label("Display", 700, 92, BONE)
	_label("Title", 700, 40, BONE)
	_label("Heading", 600, 25, BONE)
	_label("Section", 600, 17, AMBER)
	_label("Muted", 500, 18, MUTED)
	_label("Caption", 600, 14, MUTED)
	_label("Number", 700, 46, BONE)
	_label("Money", 600, 25, MOSS)
	_label("KeyCap", 700, 15, INK)

func _label(name: String, weight: int, size: int, color: Color) -> void:
	_theme.set_type_variation(name, "Label")
	_theme.set_font("font", name, load(FONT % weight))
	_theme.set_font_size("font_size", name, size)
	_theme.set_color("font_color", name, color)

func _panels() -> void:
	_theme.set_stylebox("panel", "PanelContainer", _box(PANEL, 3, 18, Color(1, 1, 1, 0.07), 1))
	_panel("HudPanel", _box(Color(0.05, 0.055, 0.04, 0.58), 3, 9))
	_panel("HudChip", _box(Color(0.05, 0.055, 0.04, 0.58), 3, 5))
	_panel("Well", _box(Color(0, 0, 0, 0.28), 3, 12))
	var banner := _box(Color(0.05, 0.055, 0.04, 0.80), 0, 10)
	banner.content_margin_left = 60
	banner.content_margin_right = 60
	_panel("BannerPanel", banner)
	_panel("KeyCapPanel", _margins(_box(BONE, 3, 0), 7, 1))
	var tooltip := _box(Color(0.03, 0.033, 0.025, 0.98), 3, 9, AMBER * Color(1, 1, 1, 0.5), 1)
	_theme.set_stylebox("panel", "TooltipPanel", tooltip)
	_theme.set_color("font_color", "TooltipLabel", BONE)
	_theme.set_font_size("font_size", "TooltipLabel", 17)

func _panel(name: String, style: StyleBox) -> void:
	_theme.set_type_variation(name, "PanelContainer")
	_theme.set_stylebox("panel", name, style)

func _buttons() -> void:
	_button("Button", 600, 21, {
		"normal": _margins(_box(Color(1, 1, 1, 0.075), 3), 16, 7),
		"hover": _margins(_box(Color(1, 1, 1, 0.16), 3), 16, 7),
		"pressed": _margins(_box(Color(AMBER, 0.35), 3), 16, 7),
		"disabled": _margins(_box(Color(1, 1, 1, 0.03), 3), 16, 7),
	}, BONE, Color.WHITE)
	_button("PrimaryButton", 700, 23, {
		"normal": _margins(_box(AMBER, 3), 24, 8),
		"hover": _margins(_box(Color("ffc163"), 3), 24, 8),
		"pressed": _margins(_box(Color("d1862a"), 3), 24, 8),
		"disabled": _margins(_box(Color(AMBER, 0.25), 3), 24, 8),
	}, INK, INK)
	# Main menu entries: plain words until pointed at.
	var nav_hover := _margins(_box(Color(AMBER, 0.16), 0), 20, 3)
	nav_hover.border_width_left = 5
	nav_hover.border_color = AMBER
	_button("NavButton", 700, 40, {
		"normal": _margins(StyleBoxEmpty.new(), 20, 3), "hover": nav_hover, "pressed": nav_hover,
		"disabled": _margins(StyleBoxEmpty.new(), 20, 3),
	}, BONE, AMBER)
	var tab_on := _margins(_box(Color(AMBER, 0.12), 0), 20, 8)
	tab_on.border_width_bottom = 3
	tab_on.border_color = AMBER
	var tab_off := _margins(_box(Color(1, 1, 1, 0.0), 0), 20, 8)
	tab_off.border_width_bottom = 3
	tab_off.border_color = Color(1, 1, 1, 0.10)
	var tab_hover := tab_off.duplicate()
	tab_hover.bg_color = Color(1, 1, 1, 0.06)
	_button("TabButton", 600, 23, {"normal": tab_off, "hover": tab_hover, "pressed": tab_on, "hover_pressed": tab_on, "disabled": tab_off}, MUTED, BONE)
	_theme.set_color("font_pressed_color", "TabButton", AMBER)
	_theme.set_color("font_hover_pressed_color", "TabButton", AMBER)
	# Cards hold their own children, so they need no text margins.
	var card := _box(Color(1, 1, 1, 0.055), 3, 0, Color(1, 1, 1, 0.0), 2)
	var card_hover := _box(Color(1, 1, 1, 0.12), 3, 0, Color(AMBER, 0.55), 2)
	var card_on := _box(Color(AMBER, 0.15), 3, 0, AMBER, 2)
	_button("CardButton", 600, 20, {"normal": card, "hover": card_hover, "pressed": card_on, "hover_pressed": card_on, "disabled": _box(Color(1, 1, 1, 0.025), 3, 0, Color(1, 1, 1, 0.0), 2)}, BONE, Color.WHITE)

func _button(name: String, weight: int, size: int, styles: Dictionary, color: Color, hover: Color) -> void:
	if name != "Button":
		_theme.set_type_variation(name, "Button")
	_theme.set_font("font", name, load(FONT % weight))
	_theme.set_font_size("font_size", name, size)
	for state in styles:
		_theme.set_stylebox(state, name, styles[state])
	var focus := _box(Color(0, 0, 0, 0), 3, 0, Color(AMBER, 0.85), 2)
	focus.draw_center = false
	_theme.set_stylebox("focus", name, focus)
	_theme.set_color("font_color", name, color)
	for state in ["font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		_theme.set_color(state, name, hover)
	_theme.set_color("font_disabled_color", name, Color(color, 0.35))

func _inputs() -> void:
	var track := _margins(_box(Color(1, 1, 1, 0.16), 2), 0, 3)
	_theme.set_stylebox("slider", "HSlider", track)
	_theme.set_stylebox("grabber_area", "HSlider", _margins(_box(AMBER, 2), 0, 3))
	_theme.set_stylebox("grabber_area_highlight", "HSlider", _margins(_box(Color("ffc163"), 2), 0, 3))
	_theme.set_icon("grabber", "HSlider", _knob(BONE))
	_theme.set_icon("grabber_highlight", "HSlider", _knob(Color.WHITE))
	_theme.set_icon("grabber_disabled", "HSlider", _knob(MUTED))
	_theme.set_stylebox("background", "ProgressBar", _box(Color(1, 1, 1, 0.14), 2))
	_theme.set_stylebox("fill", "ProgressBar", _box(AMBER, 2))
	_theme.set_type_variation("StatBar", "ProgressBar")
	_theme.set_stylebox("background", "StatBar", _box(Color(1, 1, 1, 0.10), 1))
	_theme.set_stylebox("fill", "StatBar", _box(BONE, 1))
	for bar in ["VScrollBar", "HScrollBar"]:
		_theme.set_stylebox("scroll", bar, _margins(_box(Color(1, 1, 1, 0.05), 3), 4, 4))
		_theme.set_stylebox("grabber", bar, _box(Color(1, 1, 1, 0.22), 3))
		_theme.set_stylebox("grabber_highlight", bar, _box(Color(1, 1, 1, 0.38), 3))
		_theme.set_stylebox("grabber_pressed", bar, _box(AMBER, 3))
	var line := StyleBoxLine.new()
	line.color = Color(1, 1, 1, 0.10)
	_theme.set_stylebox("separator", "HSeparator", line)
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
		_theme.set_stylebox(state, "CheckButton", StyleBoxEmpty.new())
	_theme.set_icon("checked", "CheckButton", _switch(true))
	_theme.set_icon("unchecked", "CheckButton", _switch(false))

func _box(color: Color, radius: int = 0, margin: float = 0.0, border: Color = Color.TRANSPARENT, border_width: int = 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	style.set_content_margin_all(margin)
	style.border_color = border
	style.set_border_width_all(border_width)
	return style

func _margins(style: StyleBox, horizontal: float, vertical: float) -> StyleBox:
	style.content_margin_left = horizontal
	style.content_margin_right = horizontal
	style.content_margin_top = vertical
	style.content_margin_bottom = vertical
	return style

func _knob(color: Color) -> Texture2D:
	return _paint(Vector2i(12, 22), func(p: Vector2) -> Color:
		return Color(color, _rounded(p, Vector2(6, 11), Vector2(5, 10), 2.0)))

func _switch(on: bool) -> Texture2D:
	return _paint(Vector2i(54, 28), func(p: Vector2) -> Color:
		var track := Color(AMBER if on else Color(1, 1, 1, 0.16), (1.0 if on else 0.18) * _rounded(p, Vector2(27, 14), Vector2(26, 13), 3.0))
		var knob := _rounded(p, Vector2(41 if on else 13, 14), Vector2(10, 10), 2.0)
		return track.blend(Color(INK if on else BONE, knob)))

func _rounded(p: Vector2, center: Vector2, half: Vector2, radius: float) -> float:
	var d := (p - center).abs() - half + Vector2.ONE * radius
	return clampf(0.5 - (d.max(Vector2.ZERO).length() + minf(maxf(d.x, d.y), 0.0) - radius), 0.0, 1.0)

func _paint(size: Vector2i, shade: Callable) -> Texture2D:
	var image := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
	for y in size.y:
		for x in size.x:
			image.set_pixel(x, y, shade.call(Vector2(x + 0.5, y + 0.5)))
	return ImageTexture.create_from_image(image)
