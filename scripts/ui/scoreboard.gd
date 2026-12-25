## Hold-to-view scoreboard: both teams, their side, and per-player stats.
class_name Scoreboard
extends OverlayPanel

const PORTRAIT_WIDTH := 46
const COLUMNS := [["", 190], ["Dinosaur", 130], ["Kills", 62], ["Deaths", 66], ["Assists", 70], ["Damage", 80], ["Plants", 64], ["Defuses", 70], ["Money", 86]]

var _table: BoxContainer

func build() -> void:
	title_label.text = "Scoreboard"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	backdrop.color.a = 0.45
	_table = UiKit.column(3)
	content.add_child(_table)

func refresh() -> void:
	if not Game.has_session():
		return
	var session := Game.session
	title_label.text = "%s, %s" % [session.map_definition.display_name, Config.mode.display_name]
	subtitle_label.text = "Round %d. First to %d wins, sides switch after round %d." % [
		session.match_manager.round_number, Config.game.rounds_to_win, Config.game.switch_sides_after_round]
	UiKit.clear(_table)
	fill(_table, session)

## Also used by the match-end screen.
static func fill(table: BoxContainer, session: MatchSession) -> void:
	for team in session.teams.all():
		var color := Settings.team_color(team.id)
		var heading := UiKit.row(12, [UiKit.label(str(team.score), &"Number", color), UiKit.label(team.name, &"Heading", color),
			UiKit.label(GameEnums.side_name(team.side).to_lower(), &"Muted")])
		for child: Control in heading.get_children():
			child.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		table.add_child(heading)
		table.add_child(_row(COLUMNS.map(func(c): return c[0]), &"Caption"))
		var members: Array = session.teams.members_of(team.id).duplicate()
		members.sort_custom(func(a, b): return a.score["kills"] > b.score["kills"])
		for character in members:
			var row := _row([character.character_name, character.class_data.display_name,
				character.score["kills"], character.score["deaths"], character.score["assists"], int(character.score["damage"]),
				character.score["plants"], character.score["defuses"], UiKit.money(character.money)], &"",
				UiKit.picture(UiKit.class_portrait(character.class_id), Vector2(PORTRAIT_WIDTH, 34)))
			if not character.health.alive:
				row.modulate = Color(1, 1, 1, 0.42)
			var strip := PanelContainer.new()
			strip.theme_type_variation = &"HudChip"
			if character == session.local_player:
				strip.self_modulate = Color(UiKit.AMBER, 1.0) * 3.0
			strip.add_child(row)
			table.add_child(strip)
		table.add_child(UiKit.spacer(Vector2(0, 8), false))

static func _row(cells: Array, variation: StringName, portrait: Control = null) -> BoxContainer:
	var row := UiKit.row(0, [portrait if portrait != null else UiKit.spacer(Vector2(PORTRAIT_WIDTH, 0), false)])
	for index in cells.size():
		var label := UiKit.label(str(cells[index]), variation)
		label.custom_minimum_size.x = COLUMNS[index][1]
		if index >= 2:
			label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		row.add_child(label)
	return row
