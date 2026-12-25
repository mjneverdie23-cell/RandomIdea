## Everything about one item: a turning model, what it is based on, and its ratings
## compared with the weapon it would replace. Shared by the buy menu and the armory.
class_name WeaponDetail
extends BoxContainer

var _stage := ModelStage.new()
var _glyph: TextureRect
var _name := UiKit.label("", &"Heading")
var _kind := UiKit.label("", &"Section")
var _text: Label
var _ratings := UiKit.column(7)
var _facts := UiKit.label("", &"Muted")
var _width: float

func _init(width: float = 400.0, stage_height: float = 200.0) -> void:
	vertical = true
	_width = width
	custom_minimum_size.x = width
	add_theme_constant_override("separation", 7)
	_stage.custom_minimum_size = Vector2(width, stage_height)
	_glyph = UiKit.picture(null, Vector2(width, stage_height), UiKit.BONE)
	_text = UiKit.paragraph("", width, &"Muted")
	for node in [_stage, _glyph, _kind, _name, _text, _ratings, _facts]:
		add_child(node)

func show_item(item: Resource, compare_to: WeaponData = null) -> void:
	var weapon := item as WeaponData
	_stage.visible = weapon != null
	_glyph.visible = weapon == null
	_ratings.visible = weapon != null
	_facts.visible = weapon != null
	_name.text = item.display_name
	_text.text = item.description
	if weapon == null:
		_kind.text = "GEAR"
		_glyph.texture = UiKit.item_art(item.id)
		return
	_stage.show_weapon(weapon)
	_kind.text = UiKit.CATEGORY_SINGULAR[weapon.category].to_upper()
	if weapon.inspired_by != "":
		_kind.text += "   -   AFTER THE %s" % weapon.inspired_by.to_upper()
	_facts.text = "%s   -   %s   -   $%d per kill" % [UiKit.FIRE_MODES[weapon.fire_mode],
		"no ammo" if weapon.mag_size < 0 else "%d in the magazine, %d spare" % [weapon.mag_size, weapon.reserve_ammo], weapon.kill_reward]
	if weapon.suppressed:
		_facts.text += "\nSuppressed: stays off the enemy radar."
	UiKit.clear(_ratings)
	var other := UiKit.weapon_ratings(compare_to) if compare_to != null and compare_to != weapon else []
	var ratings := UiKit.weapon_ratings(weapon)
	for index in ratings.size():
		_ratings.add_child(_rating_row(ratings[index], other[index][1] if not other.is_empty() else -1.0))

func _rating_row(rating: Array, before: float) -> Control:
	var name := UiKit.label(rating[0], &"Muted")
	name.custom_minimum_size.x = 82
	var bar := ProgressBar.new()
	bar.theme_type_variation = &"StatBar"
	bar.show_percentage = false
	bar.max_value = 1.0
	bar.step = 0.001
	bar.value = rating[1]
	bar.custom_minimum_size = Vector2(_width - 82 - 92 - 20, 9)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var amount := UiKit.label(rating[2], &"Muted")
	amount.custom_minimum_size.x = 92
	amount.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	if before >= 0.0:
		# Show the difference: green where this one is better, red where it is worse.
		var low := minf(before, rating[1])
		var better: bool = rating[1] >= before
		bar.draw.connect(func():
			var from := low * bar.size.x
			var width := absf(rating[1] - before) * bar.size.x
			bar.draw_rect(Rect2(from, 0, width, bar.size.y), UiKit.MOSS if better else Color(UiKit.DANGER, 0.75)))
		if absf(rating[1] - before) > 0.02:
			amount.add_theme_color_override("font_color", UiKit.MOSS if better else UiKit.DANGER)
	return UiKit.row(10, [name, bar, amount])
