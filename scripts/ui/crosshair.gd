## The crosshair, drawn from the player's crosshair settings.
##
## `spread_pixels` opens it; `preview` ignores the game and shows it at rest.
class_name Crosshair
extends Control

var preview: bool = false
var spread_pixels: float = 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)
	Settings.changed.connect(func(key: StringName, _value):
		if String(key).begins_with("crosshair"):
			queue_redraw())

func set_spread(pixels: float) -> void:
	if absf(pixels - spread_pixels) > 0.25:
		spread_pixels = pixels
		queue_redraw()

func _draw() -> void:
	var style: int = Settings.get_value(&"crosshair_style")
	var color := Color(Settings.get_value(&"crosshair_color"), Settings.get_value(&"crosshair_opacity"))
	var length: float = Settings.get_value(&"crosshair_size")
	var thickness: float = Settings.get_value(&"crosshair_thickness")
	var gap: float = Settings.get_value(&"crosshair_gap")
	if Settings.get_value(&"crosshair_dynamic") and not preview:
		gap += spread_pixels
	var outline: bool = Settings.get_value(&"crosshair_outline")
	var middle := (size * 0.5).floor()
	var dark := Color(0, 0, 0, color.a * 0.75)

	if style == 3:
		var radius := gap + length * 0.5
		if outline:
			draw_arc(middle, radius, 0, TAU, 48, dark, thickness + 2.0, true)
		draw_arc(middle, radius, 0, TAU, 48, color, thickness, true)
	elif style != 2:
		var half := floorf(thickness * 0.5)
		var bars: Array[Rect2] = [
			Rect2(middle.x + gap, middle.y - half, length, thickness),
			Rect2(middle.x - gap - length, middle.y - half, length, thickness),
			Rect2(middle.x - half, middle.y + gap, thickness, length)]
		if style != 4:
			bars.append(Rect2(middle.x - half, middle.y - gap - length, thickness, length))
		if outline:
			for bar in bars:
				draw_rect(bar.grow(1.0), dark)
		for bar in bars:
			draw_rect(bar, color)
	if style in [1, 2, 3]:
		var dot := Rect2(middle - Vector2.ONE * floorf(thickness * 0.5), Vector2.ONE * thickness)
		if style == 2:
			dot = dot.grow(1.0)
		if outline:
			draw_rect(dot.grow(1.0), dark)
		draw_rect(dot, color)
