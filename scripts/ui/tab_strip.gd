## A row (or column) of mutually exclusive tabs.
class_name TabStrip
extends BoxContainer

signal selected(id: StringName)

var current: StringName = &""
var _buttons: Dictionary = {}
var _group := ButtonGroup.new()

func _init(is_vertical: bool = false) -> void:
	vertical = is_vertical
	add_theme_constant_override("separation", 2)

func add_tab(id: StringName, text: String) -> Button:
	var button := Button.new()
	button.text = text
	button.theme_type_variation = &"TabButton"
	button.toggle_mode = true
	button.button_group = _group
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT if vertical else HORIZONTAL_ALIGNMENT_CENTER
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.pressed.connect(select.bind(id))
	UiKit.add_sounds(button)
	add_child(button)
	_buttons[id] = button
	return button

func clear() -> void:
	UiKit.clear(self)
	_buttons.clear()

func has_tab(id: StringName) -> bool:
	return _buttons.has(id)

func ids() -> Array:
	return _buttons.keys()

func select(id: StringName) -> void:
	if not _buttons.has(id):
		return
	current = id
	for other in _buttons:
		(_buttons[other] as Button).set_pressed_no_signal(other == id)
	selected.emit(id)

func step(direction: int) -> void:
	var order := ids()
	if not order.is_empty():
		select(order[posmod(order.find(current) + direction, order.size())])
