## A thrown explosive. Physics comes from RigidBody3D, so bouncing off geometry
## is the engine's job rather than ours.
class_name Grenade
extends RigidBody3D

## Drag once it has touched something. An egg on dirt settles instead of rolling away.
const GROUND_DRAG := 3.5

var data: EquipmentData
var owner_character
var combat
var fuse_remaining: float = 2.5

func setup(p_data: EquipmentData, p_owner, p_combat) -> void:
	data = p_data
	owner_character = p_owner
	combat = p_combat
	fuse_remaining = p_data.fuse_time

	collision_layer = 4
	collision_mask = 1
	gravity_scale = 1.0
	continuous_cd = true

	var shape := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.18
	shape.shape = sphere
	add_child(shape)

	var material := PhysicsMaterial.new()
	material.bounce = p_data.bounce
	material.friction = 0.6
	physics_material_override = material

	contact_monitor = true
	max_contacts_reported = 1
	body_entered.connect(func(_body):
		linear_damp = GROUND_DRAG
		angular_damp = GROUND_DRAG)

	add_child(_create_visual())

func _create_visual() -> Node3D:
	var path := "%s/frag_egg.glb" % WeaponModel.MODEL_DIR
	if CharacterModels.use_art and ResourceLoader.exists(path):
		var egg: Node3D = MaterialLibrary.apply((load(path) as PackedScene).instantiate())
		egg.scale = Vector3.ONE * 2.2
		return egg
	var ball := MeshInstance3D.new()
	var sphere_mesh := SphereMesh.new()
	sphere_mesh.radius = 0.18
	sphere_mesh.height = 0.36
	ball.mesh = sphere_mesh
	return ball

func _physics_process(delta: float) -> void:
	fuse_remaining -= delta
	if fuse_remaining <= 0.0:
		combat.explode_grenade(self)
		queue_free()
