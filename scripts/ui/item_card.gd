## One pickable item in a list: picture, name, price and state.
class_name ItemCard
extends Button

func _init(item: Resource, status: String = "", dimmed: bool = false, key: String = "") -> void:
	theme_type_variation = &"CardButton"
	custom_minimum_size = Vector2(430, 74)
	var art := UiKit.picture(UiKit.item_art(item.id), Vector2(136, 56))
	if item is EquipmentData:
		art.custom_minimum_size.x = 136
		art.modulate = UiKit.BONE
	var titles := UiKit.column(-2, [UiKit.label(item.display_name, &"Heading"),
		UiKit.label(item.inspired_by if item is WeaponData and item.inspired_by != "" else _summary(item), &"Muted")])
	titles.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titles.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	(titles.get_child(1) as Label).text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var row := UiKit.row(14, [art, titles])
	if status != "":
		var side := UiKit.label(status, &"Money")
		side.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(side)
	if key != "":
		row.add_child(_key_hint(key))
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	row.offset_right = -14
	add_child(row)
	_ignore_mouse(row)
	if dimmed:
		row.modulate = Color(1, 1, 1, 0.38)
	UiKit.add_sounds(self)

func _summary(item: Resource) -> String:
	return item.description if item is EquipmentData else UiKit.CATEGORY_SINGULAR[item.category]

func _key_hint(key: String) -> Control:
	var cap := PanelContainer.new()
	cap.theme_type_variation = &"KeyCapPanel"
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cap.add_child(UiKit.label(key, &"KeyCap"))
	return cap

func _ignore_mouse(node: Node) -> void:
	if node is Control:
		node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in node.get_children():
		_ignore_mouse(child)
