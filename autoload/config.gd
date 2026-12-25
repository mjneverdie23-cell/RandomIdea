## Loads every data resource once and hands it out by id.
##
## Nothing else in the project loads a .tres directly, so where the data lives is
## a decision made in exactly one file. Everything here is read-only at runtime -
## tune the .tres files in the inspector, or edit them at import time.
extends Node

const CONFIG_DIR := "res://data/config"
const WEAPON_DIR := "res://data/weapons"
const EQUIPMENT_DIR := "res://data/equipment"
const CLASS_DIR := "res://data/classes"
const ABILITY_DIR := "res://data/abilities"
const MODE_DIR := "res://data/modes"

## Tuning for match, round, bomb, economy, combat and movement, as changed by `mode`.
var game: GameConfig
## The game mode being played. Change it with set_mode().
var mode: GameModeData
## Bot difficulty and behaviour.
var bots: BotConfig

var weapons: Dictionary = {}      ## StringName -> WeaponData
var equipment: Dictionary = {}    ## StringName -> EquipmentData
var classes: Dictionary = {}      ## StringName -> CharacterClassData
var abilities: Dictionary = {}    ## StringName -> AbilityData
## Class ids in a stable order - used by the class picker and bot rotation.
var class_ids: Array[StringName] = []
var modes: Dictionary = {}        ## StringName -> GameModeData
## Mode ids in menu order.
var mode_ids: Array[StringName] = []

var _base_game: GameConfig

func _ready() -> void:
	reload()

func reload() -> void:
	game = load("%s/game_config.tres" % CONFIG_DIR) as GameConfig
	bots = load("%s/bot_config.tres" % CONFIG_DIR) as BotConfig
	if game == null:
		push_error("Config: data/config/game_config.tres is missing. Run tools/generate_data.gd.")
		game = GameConfig.new()
	if bots == null:
		bots = BotConfig.new()

	weapons = _load_directory(WEAPON_DIR)
	equipment = _load_directory(EQUIPMENT_DIR)
	classes = _load_directory(CLASS_DIR)
	abilities = _load_directory(ABILITY_DIR)

	class_ids.clear()
	var keys := classes.keys()
	keys.sort()
	for key in keys:
		class_ids.append(key)

	_base_game = game
	modes = _load_directory(MODE_DIR)
	mode_ids.assign(modes.keys())
	mode_ids.sort_custom(func(a, b): return modes[a].order < modes[b].order)
	if not mode_ids.is_empty():
		set_mode(mode_ids[0])

## Makes `game` the rules of a mode. Applies to matches configured from here on.
func set_mode(id: StringName) -> void:
	if not modes.has(id):
		push_warning("Config: unknown game mode '%s'" % id)
		return
	mode = modes[id]
	game = _base_game
	if mode.overrides.is_empty():
		return
	game = _base_game.duplicate()
	for property in mode.overrides:
		if property in game:
			game.set(property, mode.overrides[property])
		else:
			push_error("Config: mode '%s' overrides '%s', which GameConfig does not have" % [id, property])

func _load_directory(path: String) -> Dictionary:
	var out := {}
	var dir := DirAccess.open(path)
	if dir == null:
		push_error("Config: cannot open %s" % path)
		return out
	for file_name in dir.get_files():
		# Exported projects rename .tres to .remap; strip either suffix.
		var clean := file_name.trim_suffix(".remap")
		if not clean.ends_with(".tres"):
			continue
		var resource: Resource = load("%s/%s" % [path, clean])
		if resource == null or not ("id" in resource):
			continue
		out[resource.id] = resource
	return out

# ------------------------------------------------------------------ lookups --
func weapon(id: StringName) -> WeaponData:
	return weapons.get(id)

func equipment_item(id: StringName) -> EquipmentData:
	return equipment.get(id)

## Either a weapon or a piece of equipment - the shop treats both as "items".
func item(id: StringName) -> Resource:
	if weapons.has(id):
		return weapons[id]
	return equipment.get(id)

func character_class(id: StringName) -> CharacterClassData:
	if classes.has(id):
		return classes[id]
	return classes.get(default_class_id())

func ability(id: StringName) -> AbilityData:
	return abilities.get(id)

func default_class_id() -> StringName:
	return &"RANGER" if classes.has(&"RANGER") else (class_ids[0] if class_ids.size() > 0 else &"")

## Whether a class is allowed to carry an item, by category and by explicit list.
func is_item_allowed_for_class(item_id: StringName, class_id: StringName) -> bool:
	var data := item(item_id)
	if data == null:
		return false
	var class_data := character_class(class_id)
	if class_data == null:
		return false
	if "allowed_classes" in data and not data.allowed_classes.is_empty():
		if not data.allowed_classes.has(class_id):
			return false
	var category: int = data.category if "category" in data else GameEnums.WeaponCategory.EQUIPMENT
	return class_data.allowed_categories.has(category)

# --------------------------------------------------------------------- maps --
## TO ADD A MAP: write `scripts/maps/<name>_map.gd` with a static `build()` that
## returns a MapDefinition, then add a branch here.
func get_map(map_id: StringName = &"jurassic_basin") -> MapDefinition:
	match map_id:
		&"jurassic_basin":
			return JurassicBasinMap.build()
	push_warning("Config: unknown map '%s', falling back to jurassic_basin" % map_id)
	return JurassicBasinMap.build()

func map_ids() -> Array[StringName]:
	return [&"jurassic_basin"]
