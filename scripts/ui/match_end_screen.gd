## Final result, shown when a team reaches the round target.
class_name MatchEndScreen
extends OverlayPanel

signal restart_pressed()
signal main_menu_pressed()
## UIRoot shows the screen; this only reports that there is something to show.
signal result_ready()

var _table: BoxContainer
var _result := {}

func build() -> void:
	title_label.add_theme_font_size_override("font_size", 64)
	_table = UiKit.column(3)
	content.add_child(_table)
	add_button("Leave match", func(): main_menu_pressed.emit())
	add_footer_spacer()
	add_button("Play again", func(): restart_pressed.emit(), true)
	Events.match_ended.connect(func(winner: int, reason: String, scores: Dictionary):
		_result = {"winner": winner, "reason": reason, "scores": scores}
		result_ready.emit())

func refresh() -> void:
	if _result.is_empty() or not Game.has_session():
		return
	var session := Game.session
	var player := Game.local_player()
	var winner := session.teams.get_team(_result["winner"])
	var won: bool = winner != null and player != null and player.team_id == winner.id
	title_label.text = "Draw" if winner == null else ("Victory" if won else "Defeat")
	title_label.add_theme_color_override("font_color", UiKit.BONE if winner == null else (UiKit.AMBER if won else UiKit.DANGER))
	var best: Character = session.characters.reduce(func(a, b): return b if b.score["kills"] > a.score["kills"] else a)
	subtitle_label.text = "%s led the match with %d kills as %s." % [best.character_name, best.score["kills"], best.class_data.display_name]
	UiKit.clear(_table)
	Scoreboard.fill(_table, session)
