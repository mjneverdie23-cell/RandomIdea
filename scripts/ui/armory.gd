## Browse every weapon in the game outside a match. Built from data/weapons/.
class_name Armory
extends OverlayPanel

var tabs: TabStrip
var _cards: BoxContainer
var _detail: WeaponDetail
var _users: Label

func build() -> void:
	title_label.text = "Armory"
	subtitle_label.text = "%d weapons, each borrowing its shape and handling from a real one." % (Config.weapons.size() - 1)
	tabs = TabStrip.new()
	for category in ShopSystem.CATEGORY_ORDER:
		if category != GameEnums.WeaponCategory.EQUIPMENT:
			tabs.add_tab(StringName(str(category)), ShopSystem.CATEGORY_NAMES[category])
	tabs.selected.connect(_show_category)
	content.add_child(tabs)
	var left := UiKit.column(0)
	_cards = add_scroll(left, Vector2(470, 500), 6)
	_detail = WeaponDetail.new(520, 230)
	_users = UiKit.label("", &"Muted")
	content.add_child(UiKit.row(24, [left, UiKit.column(8, [_detail, _users])]))
	add_footer_spacer()
	add_button("Back", func(): close_requested.emit(), true)

func refresh() -> void:
	tabs.select(tabs.current if tabs.current != &"" else tabs.ids()[2])

func _show_category(id: StringName) -> void:
	UiKit.clear(_cards)
	var weapons := Config.weapons.values().filter(func(w): return str(w.category) == String(id))
	weapons.sort_custom(func(a, b): return a.price < b.price)
	for weapon: WeaponData in weapons:
		var card := ItemCard.new(weapon, UiKit.money(weapon.price) if weapon.price > 0 else "Issued")
		card.mouse_entered.connect(_inspect.bind(weapon))
		card.focus_entered.connect(_inspect.bind(weapon))
		_cards.add_child(card)
	_inspect(weapons[0])

func _inspect(weapon: WeaponData) -> void:
	_detail.show_item(weapon)
	var names := PackedStringArray()
	for class_id in Config.class_ids:
		if Config.is_item_allowed_for_class(weapon.id, class_id):
			names.append(Config.character_class(class_id).display_name)
	_users.text = "Carried by %s" % ", ".join(names)
