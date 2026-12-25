## Dinosaur picker: portraits on the left, the living model in the middle, stats and
## abilities on the right.
##
## Built from `data/classes/`, so a new class resource is selectable automatically.
class_name ClassSelect
extends OverlayPanel

var _list: BoxContainer
var _stage: ModelStage
var _info: BoxContainer
var _confirm: Button
var _group := ButtonGroup.new()
var _chosen: StringName = &""

func build() -> void:
	title_label.text = "Choose your dinosaur"
	_list = UiKit.column(8)
	_stage = ModelStage.new()
	_stage.custom_minimum_size = Vector2(430, 540)
	_info = UiKit.column(10)
	_info.custom_minimum_size.x = 430
	content.add_child(UiKit.row(22, [_list, _stage, _info]))
	add_footer_spacer()
	add_button("Cancel", func(): close_requested.emit())
	_confirm = add_button("Play as", _on_confirm, true)

func refresh() -> void:
	var player := Game.local_player()
	var in_match: bool = Game.round_phase() != GameEnums.RoundPhase.WARMUP
	subtitle_label.text = "Changing now replaces your weapons." if in_match else "You can change again in any buy phase."
	UiKit.clear(_list)
	for class_id in Config.class_ids:
		var data: CharacterClassData = Config.character_class(class_id)
		var card := Button.new()
		card.theme_type_variation = &"CardButton"
		card.toggle_mode = true
		card.button_group = _group
		card.custom_minimum_size = Vector2(290, 100)
		var row := UiKit.row(12, [UiKit.picture(UiKit.class_portrait(class_id), Vector2(92, 92)),
			UiKit.column(-2, [UiKit.label(data.display_name, &"Heading"), UiKit.label(data.role, &"Muted")])])
		row.get_child(1).size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 4)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.get_child(1).mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(row)
		card.pressed.connect(_choose.bind(class_id))
		UiKit.add_sounds(card)
		_list.add_child(card)
		if player != null and player.class_id == class_id:
			card.set_pressed_no_signal(true)
	_choose(player.class_id if player != null else Config.class_ids[0])

func _choose(class_id: StringName) -> void:
	_chosen = class_id
	var data: CharacterClassData = Config.character_class(class_id)
	var player := Game.local_player()
	var favourite: StringName = data.bot_buy_priority[0] if not data.bot_buy_priority.is_empty() else data.starting_secondary
	_stage.show_class(data, Settings.team_color(player.team_id if player != null else 0), favourite)
	_confirm.text = "Play as %s" % data.display_name

	UiKit.clear(_info)
	_info.add_child(UiKit.label("%s   -   %s" % [data.species.to_upper(), data.role.to_upper()], &"Section"))
	_info.add_child(UiKit.label(data.display_name, &"Title"))
	_info.add_child(UiKit.paragraph(data.description, 430, &"Muted"))
	for stat in [
			["Health", data.max_health / 200.0, str(int(data.max_health))],
			["Speed", (data.move_speed - 3.5) / 3.5, "%.1f m/s" % data.move_speed],
			["Armour", data.max_armor / 150.0, "%d, up to %d" % [int(data.starting_armor), int(data.max_armor)]],
			["Resilience", (1.6 - data.damage_taken_multiplier) / 0.9, "x%.2f damage" % data.damage_taken_multiplier]]:
		_info.add_child(_stat(stat[0], clampf(stat[1], 0.05, 1.0), stat[2]))
	_info.add_child(UiKit.spacer(Vector2(0, 2), false))
	var actions := [&"ability_primary", &"ability_secondary"]
	for index in data.abilities.size():
		_info.add_child(_ability(Config.ability(data.abilities[index]), UiKit.key_text(actions[index]) if index < actions.size() else ""))
	_info.add_child(UiKit.spacer(Vector2(0, 2), false))
	var carries := PackedStringArray()
	for category in data.allowed_categories:
		if ShopSystem.CATEGORY_NAMES.has(category) and category not in [GameEnums.WeaponCategory.EQUIPMENT, GameEnums.WeaponCategory.MELEE]:
			carries.append(ShopSystem.CATEGORY_NAMES[category])
	_info.add_child(UiKit.paragraph("Carries %s" % ", ".join(carries).to_lower().replace("smgs", "SMGs"), 430, &"Muted"))

func _stat(name: String, value: float, text: String) -> Control:
	var title := UiKit.label(name, &"Muted")
	title.custom_minimum_size.x = 86
	var bar := ProgressBar.new()
	bar.theme_type_variation = &"StatBar"
	bar.show_percentage = false
	bar.max_value = 1.0
	bar.step = 0.001
	bar.value = value
	bar.custom_minimum_size = Vector2(200, 9)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var amount := UiKit.label(text, &"Muted")
	amount.custom_minimum_size.x = 112
	amount.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	return UiKit.row(10, [title, bar, amount])

func _ability(ability: AbilityData, key: String) -> Control:
	var well := PanelContainer.new()
	well.theme_type_variation = &"Well"
	var cooldown := "%d s cooldown" % int(ability.cooldown)
	if ability.charges_per_round > 0:
		cooldown += ", %d per round" % ability.charges_per_round
	well.add_child(UiKit.row(14, [
		UiKit.picture(UiKit.item_art(ability.id), Vector2(46, 46), UiKit.AMBER),
		UiKit.column(0, [
			UiKit.label("%s   [%s]" % [ability.display_name, key], &"Heading"),
			UiKit.paragraph(ability.description, 330, &"Muted"),
			UiKit.label(cooldown, &"Caption")])]))
	return well

func _on_confirm() -> void:
	var player := Game.local_player()
	if player != null and player.class_id != _chosen:
		if not Game.session.set_local_player_class(_chosen):
			subtitle_label.text = "You can only change during a buy phase."
			return
	close_requested.emit()
