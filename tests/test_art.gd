## Data and art must agree: anything the data names has to exist and fit.
extends TestCase

func test_every_weapon_has_a_model_a_picture_and_a_sound() -> void:
	for id in Config.weapons:
		var data: WeaponData = Config.weapon(id)
		check(ResourceLoader.exists("res://assets/audio/weapon.fire.%s.wav" % id), "%s has a firing sound" % id)
		if data.is_melee():
			continue
		check(ResourceLoader.exists("res://assets/ui/weapons/%s.webp" % id), "%s has a picture" % id)
		if not WeaponModel.has_art(data):
			check(false, "%s has a model" % id)
			continue
		var model := WeaponModel.create(data)
		for marker in ["muzzle", "sight", "foregrip"]:
			check(model.find_child(marker, true, false) != null, "%s marks its %s" % [id, marker])
		check_less(model.marker("muzzle").z, -0.05, "%s points forwards" % id)
		model.free()

func test_every_class_has_a_rigged_model_that_fits_its_hitbox() -> void:
	for id in Config.class_ids:
		var data := Config.character_class(id)
		check(UiKit.class_portrait(id) != null, "%s has a portrait" % id)
		check(DinosaurModel.exists(data.model_key), "%s has a model" % id)
		if not DinosaurModel.exists(data.model_key):
			continue
		var model := DinosaurModel.create(data, Color.WHITE)
		add_child(model)
		var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		for bone in DinosaurModel.PARENTS:
			check(skeleton.find_bone(bone) >= 0, "%s has a %s bone" % [id, bone])
		# Headshots are the top slice of the capsule, so that is where the head must be.
		var head := skeleton.get_bone_global_rest(skeleton.find_bone("head")).origin.y
		check_greater(head, data.hitbox_height * Config.game.head_zone_fraction, "the %s head is in the headshot zone" % id)
		check_less(head, data.hitbox_height, "the %s head is inside the hitbox" % id)
		model.queue_free()

func test_everything_the_interface_shows_has_an_icon() -> void:
	for id in Config.abilities:
		check(UiKit.icon(id) != null, "%s has an icon" % id)
	for id in Config.equipment:
		check(UiKit.item_art(id) != UiKit.icon("skull"), "%s has an icon" % id)
	for source in [&"bomb", &"fall", &"melee_claws"]:
		check(UiKit.item_art(source) != UiKit.icon("skull"), "death by %s has an icon" % source)

## Cover has to stop bullets where it looks like it does.
func test_props_look_as_big_as_they_are() -> void:
	var map := Config.get_map(&"jurassic_basin")
	for prop in map.props:
		if prop.model == &"" or prop.size == Vector3.ZERO:
			continue
		var path := "res://assets/models/props/%s.glb" % prop.model
		check(ResourceLoader.exists(path), "%s exists" % prop.model)
		if not ResourceLoader.exists(path):
			continue
		var art: Node3D = (load(path) as PackedScene).instantiate()
		var low := Vector3.INF
		var high := -Vector3.INF
		var turn := Basis(Vector3.UP, deg_to_rad(prop.model_yaw))
		var top := 0.0
		for mesh: MeshInstance3D in art.find_children("*", "MeshInstance3D", true, false):
			for vertex in mesh.mesh.get_faces():
				var point := turn * (mesh.transform * vertex)
				top = maxf(top, point.y)
				# Roots are buried and branches spread overhead: compare what players meet.
				if point.y >= 0.0 and point.y <= 2.2:
					low = low.min(point)
					high = high.max(point)
		art.free()
		for axis in [0, 2]:
			check_almost(high[axis] - low[axis], prop.size[axis], maxf(0.6, prop.size[axis] * 0.25),
				"%s (%s) is as wide as its collider on axis %d" % [prop.id, prop.model, axis])
		check_greater(top, prop.size.y - 0.3, "%s (%s) is as tall as its collider" % [prop.id, prop.model])
		if prop.size.y < 4.0:
			check_less(top, prop.size.y + 0.45, "%s (%s) is no taller than its collider" % [prop.id, prop.model])
