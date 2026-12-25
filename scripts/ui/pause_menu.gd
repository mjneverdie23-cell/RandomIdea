## Esc during a match. The simulation is paused while this is open.
class_name PauseMenu
extends OverlayPanel

signal settings_pressed()
signal class_pressed()
signal armory_pressed()
signal restart_pressed()
signal main_menu_pressed()

func build() -> void:
	title_label.text = "Paused"
	content.custom_minimum_size.x = 380
	for entry in [["Resume", close_requested], ["Settings", settings_pressed], ["Dinosaur", class_pressed], ["Armory", armory_pressed], ["Restart match", restart_pressed], ["Leave match", main_menu_pressed]]:
		var target: Signal = entry[1]
		var button := UiKit.button(entry[0], func(): target.emit(), &"NavButton")
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.add_theme_font_size_override("font_size", 30)
		content.add_child(button)

func refresh() -> void:
	if not Game.has_session():
		return
	var teams := Game.session.teams
	subtitle_label.text = "%s %d, %s %d. First to %d." % [
		teams.get_team(0).name, teams.get_team(0).score, teams.get_team(1).name, teams.get_team(1).score, Config.game.rounds_to_win]
