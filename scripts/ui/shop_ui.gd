## Buy menu: a tab per category, a card per item, and the full detail of whatever is
## under the pointer.
##
## Renders whatever ShopSystem reports for the local player, including *why* an item is
## unavailable, so new items or restrictions in the data need no change here.
class_name ShopUI
extends OverlayPanel

signal class_change_requested()

var tabs: TabStrip
var _cards: BoxContainer
var _detail: WeaponDetail
var _wallet: Label
var _clock: Label
var _carried: Label
var _message: Label
var _shown: Array[Dictionary] = []

func build() -> void:
	title_label.text = "Buy menu"
	_clock = UiKit.label("", &"Heading")
	_wallet = UiKit.label("", &"Money")
	_wallet.add_theme_font_size_override("font_size", 38)
	header.add_theme_constant_override("separation", 26)
	header.add_child(_clock)
	header.add_child(_wallet)

	tabs = TabStrip.new(true)
	tabs.custom_minimum_size.x = 170
	tabs.selected.connect(func(_id): _show_category())
	var left := UiKit.column(10, [tabs])
	var middle := UiKit.column(8)
	_cards = add_scroll(middle, Vector2(470, 520), 6)
	_detail = WeaponDetail.new(400, 190)
	content.add_child(UiKit.row(20, [left, middle, _detail]))

	_carried = UiKit.label("", &"Muted")
	_message = UiKit.label("", &"", UiKit.DANGER)
	footer.add_child(_carried)
	add_footer_spacer()
	footer.add_child(_message)
	add_button("Change dinosaur", func(): class_change_requested.emit())
	add_button("Close", func(): close_requested.emit(), true)

func refresh() -> void:
	var player := Game.local_player()
	if player == null:
		return
	_message.text = ""
	subtitle_label.text = "%s, %s. Number keys buy, Q and E change category." % [player.class_data.display_name, player.class_data.role.to_lower()]
	# The menu covers the line on the HUD that says so.
	if Game.session.bomb_sites.size() == 1:
		subtitle_label.text = "Site %s is in play this round. %s" % [Game.session.bomb_sites[0].id, subtitle_label.text]
	var previous := tabs.current
	tabs.clear()
	for category in Game.session.shop.list_for(player):
		tabs.add_tab(StringName(category["name"]), category["name"])
	if not tabs.has_tab(previous):
		# A sidearm is all you can afford on a pistol round, so start there.
		previous = tabs.ids()[0]
		if player.money >= 2000 and tabs.ids().size() > 1:
			previous = tabs.ids()[1]
	tabs.select(previous)

func _show_category() -> void:
	var player := Game.local_player()
	_wallet.text = UiKit.money(player.money)
	_carried.text = _describe_loadout(player)
	UiKit.clear(_cards)
	_shown.clear()
	for category in Game.session.shop.list_for(player):
		if category["name"] == String(tabs.current):
			_shown.assign(category["items"])
	for index in _shown.size():
		var entry := _shown[index]
		var item := Config.item(entry["id"])
		var status := UiKit.money(entry["price"])
		if entry["owned"]:
			status = "Full" if item is EquipmentData and item.effect == EquipmentData.Effect.HEAL else "Owned"
		var card := ItemCard.new(item, status, not entry["available"] and not entry["owned"], str(index + 1))
		card.mouse_entered.connect(_inspect.bind(index))
		card.focus_entered.connect(_inspect.bind(index))
		card.pressed.connect(_buy.bind(index))
		_cards.add_child(card)
	if not _shown.is_empty():
		_inspect(0)

func _inspect(index: int) -> void:
	var item := Config.item(_shown[index]["id"])
	var carried: Weapon = Game.local_player().inventory.weapon_in(item.slot) if item is WeaponData else null
	_detail.show_item(item, carried.data if carried != null else null)

func _buy(index: int) -> void:
	var result: GameEnums.PurchaseResult = Game.session.shop.buy(Game.local_player(), _shown[index]["id"])
	var name: String = _shown[index]["name"]
	_show_category()
	_inspect(index)
	if result == GameEnums.PurchaseResult.OK:
		_message.text = ""
	else:
		var reason: String = GameEnums.PURCHASE_RESULT_TEXT.get(result, "not available")
		_message.text = "%s: %s." % [name, reason]

func _describe_loadout(player: Character) -> String:
	var names := PackedStringArray()
	for slot in InventoryComponent.SLOT_ORDER:
		var weapon := player.inventory.weapon_in(slot)
		if weapon != null and not weapon.is_melee_weapon():
			names.append(weapon.display_name())
	if player.health.armor > 0:
		names.append("%d armour%s" % [int(player.health.armor), " and helm" if player.health.has_helmet else ""])
	if player.inventory.total_grenades() > 0:
		names.append("%d Frag Egg" % player.inventory.total_grenades())
	if player.inventory.has_defuse_kit:
		names.append("Defuse Kit")
	return "Carrying: %s" % (", ".join(names) if not names.is_empty() else "claws only")

func _process(_delta: float) -> void:
	if not is_visible_in_tree() or not Game.has_session():
		return
	var rounds := Game.session.round_manager
	_clock.text = "%d s to buy" % int(ceilf(rounds.time_remaining())) if rounds.phase == GameEnums.RoundPhase.BUY else ""

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or not (event is InputEventKey and event.pressed and not event.echo):
		return
	var key: Key = event.physical_keycode
	if key == KEY_Q or key == KEY_E:
		tabs.step(-1 if key == KEY_Q else 1)
	elif key >= KEY_1 and key <= KEY_9 and key - KEY_1 < _shown.size():
		_buy(key - KEY_1)
	else:
		return
	get_viewport().set_input_as_handled()
