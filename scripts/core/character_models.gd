## ===========================================================================
##  THE MODEL SWAP POINT
## ===========================================================================
## Everything visual about a character is created here and nowhere else.
## Gameplay code never touches a mesh, and hits are tested against the class hitbox.
##
## A factory is `func(class_data: CharacterClassData, team_color: Color) -> Node3D`.
## The returned node may optionally implement any of:
##
##   set_pose(pose: Dictionary)      # see CharacterVisual.sync() for the keys
##   play_animation(name: StringName)  # &"idle" | &"run" | &"jump" | &"fire" | &"death"
##   set_team_color(color: Color)
##   set_opacity(value: float)
##
## CharacterVisual calls them only if they exist, so a factory can implement as
## much or as little as it likes.
##
## By default a class uses `assets/models/characters/<model_key>.glb`, posed by
## DinosaurModel. To replace one, either overwrite that GLB (keep the bone names listed
## in dinosaur_model.gd) or register a factory for something completely different:
##
##   CharacterModels.register(&"dino_raptor", func(class_data, team_color):
##       var model := preload("res://my_raptor.tscn").instantiate()
##       return model)
##
## A class with no GLB and no factory falls back to the labelled capsule.
class_name CharacterModels
extends RefCounted

## model key -> Callable(class_data, team_color) -> Node3D
static var factories: Dictionary = {}
## Headless matches skip the art: nobody is looking and posing it costs time.
static var use_art: bool = DisplayServer.get_name() != "headless"

static func register(model_key: StringName, factory: Callable) -> void:
	factories[model_key] = factory

static func has_model(model_key: StringName) -> bool:
	return factories.has(model_key)

## Builds the visual for a class, falling back to the capsule placeholder.
static func create(class_data: CharacterClassData, team_color: Color) -> Node3D:
	if factories.has(class_data.model_key):
		var node: Node3D = (factories[class_data.model_key] as Callable).call(class_data, team_color)
		if node != null:
			return node
	if use_art and DinosaurModel.exists(class_data.model_key):
		return DinosaurModel.create(class_data, team_color)
	return create_placeholder_capsule(class_data, team_color)

## PLACEHOLDER: a capsule with a head marker and a snout that shows facing.
## Proportions come from the class hitbox, so the visual matches what bullets hit.
static func create_placeholder_capsule(class_data: CharacterClassData, team_color: Color) -> Node3D:
	var root := Node3D.new()
	root.name = "PlaceholderCapsule"
	root.set_script(load("res://scripts/core/placeholder_capsule.gd"))
	root.build(class_data, team_color)
	return root
