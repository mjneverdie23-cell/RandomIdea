## Shared shell for menu screens: a dimmed backdrop, a centred panel with a title and
## subtitle, a content area and a footer.
##
## Subclasses fill `content` in build() and update it in refresh(). UIRoot decides which
## screen is on top; a screen only asks to leave by emitting `close_requested`.
class_name OverlayPanel
extends Control

signal close_requested()

var backdrop: ColorRect
var panel: PanelContainer
var title_label: Label
var subtitle_label: Label
## Right-hand side of the title row, for a wallet or a clock.
var header: BoxContainer
var content: BoxContainer
var footer: BoxContainer

func _ready() -> void:
	theme = UiKit.THEME
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false

	backdrop = ColorRect.new()
	backdrop.color = Color(0.03, 0.035, 0.022, 0.74)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(backdrop)

	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	centre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(centre)
	panel = PanelContainer.new()
	centre.add_child(panel)

	title_label = UiKit.label("", &"Title")
	subtitle_label = UiKit.label("", &"Muted")
	var titles := UiKit.column(0, [title_label, subtitle_label])
	titles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header = UiKit.row(12)
	header.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	content = UiKit.column(10)
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	footer = UiKit.row(10)
	panel.add_child(UiKit.column(14, [UiKit.row(16, [titles, header]), content, footer]))
	build()
	subtitle_label.visible = subtitle_label.text != ""

## Subclasses build their contents here, once.
func build() -> void:
	pass

## Subclasses refresh dynamic contents here, every time the panel opens.
func refresh() -> void:
	pass

func open() -> void:
	refresh()
	subtitle_label.visible = subtitle_label.text != ""
	visible = true

func close() -> void:
	visible = false

func add_button(text: String, callback: Callable, primary: bool = false) -> Button:
	var button := UiKit.button(text, callback, &"PrimaryButton" if primary else &"")
	button.custom_minimum_size.x = 140
	footer.add_child(button)
	return button

func add_footer_spacer() -> void:
	footer.add_child(UiKit.spacer())

## A scrolling column that fills the content area.
func add_scroll(parent: Node, size: Vector2, gap: int = 8) -> BoxContainer:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = size
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	parent.add_child(scroll)
	var list := UiKit.column(gap)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var margin := MarginContainer.new()
	margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	margin.add_theme_constant_override("margin_right", 14)
	margin.add_child(list)
	scroll.add_child(margin)
	return list
