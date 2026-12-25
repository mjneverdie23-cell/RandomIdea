## A way to play: which rules of GameConfig change, and how it is presented.
##
## Every .tres in data/modes/ is a mode. It shows up in the main menu, and
## `Config.set_mode()` applies it, so adding one needs no code.
class_name GameModeData
extends Resource

@export var id: StringName = &""
## Position in the menu, lowest first. The first mode is the default.
@export var order: int = 0
@export var display_name: String = "Mode"
@export var description: String = ""

@export_group("Rules")
## GameConfig property name -> value for this mode. Anything not listed keeps the value
## from data/config/game_config.tres.
@export var overrides: Dictionary = {}
## Put one bomb site in play per round, taking turns, instead of all of them. For teams
## too small to guard more than one.
@export var rotate_sites: bool = false
