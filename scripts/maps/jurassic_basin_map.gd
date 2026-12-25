## "AMBER BASIN" - a three-lane bomb map in a Jurassic river canyon.
##
## Layout only. Nothing here draws anything: `model` names a GLB in
## assets/models/props, and `theme` tells MapBuilder which dresser grows the cliffs,
## ground and jungle around the walkable space.
##
## HOW TO EDIT THIS MAP
##   1. Areas are the walkable footprint. Add or resize a rectangle and the walls
##      around it are regenerated automatically by CompiledMap. Two areas connect
##      wherever their rectangles touch or overlap.
##   2. Props are the cover you place inside those areas. Size is the collider;
##      `.with_model()` picks the art. Leave the model off for a plain grey block.
##   3. Decor has no collision: arches, ribs, scattered bones.
##   4. Spawns, buy zones and bomb sites are plain coordinates.
## Nothing else in the project needs to change when this file changes.
##
## Orientation: +Z north (defenders), -Z south (attackers), +X east (A side),
## -X west (B side). Y is up, floor at y = 0.
class_name JurassicBasinMap
extends RefCounted

const WOOD := Color("8a6a45")
const ROCK := Color("8d8272")
const BONE := Color("d8c7a0")

static func build() -> MapDefinition:
	var map := MapDefinition.new()
	map.id = &"jurassic_basin"
	map.display_name = "Amber Basin"
	map.cell_size = 2.0
	map.wall_height = 8.0
	map.padding = 6.0
	map.floor_color = Color("8f7a58")
	map.wall_color = Color("8d7a64")
	map.theme = &"jurassic"
	map.showcase_eye = Vector3(-2, 5.5, -34)
	map.showcase_target = Vector3(8, 5.0, 6)

	# ------------------------------------------------------------- areas --
	# Lane summary:
	#   West lane : Ramp -> B Tunnels (the gorge) -> B Site
	#   Mid lane  : Ramp -> Mid -> Mid Doors -> Mid Plaza -> (A Short | B Connector | Defender side)
	#   East lane : Ramp -> A Long -> A Site
	map.areas = [
		# attacker side
		MapArea.make(&"T_SPAWN", -30, -72, 30, -58, "Attacker Spawn", [&"spawn", &"attackers"]),
		MapArea.make(&"T_HALL", -52, -58, 52, -48, "Ramp", [&"connector"]),
		# west lane (B)
		MapArea.make(&"B_TUNNEL_LOWER", -52, -48, -40, -6, "Lower Gorge"),
		MapArea.make(&"B_TUNNEL_UPPER", -56, -6, -36, 24, "Upper Gorge"),
		MapArea.make(&"B_SITE", -58, 24, -28, 46, "B Site", [&"site", &"site_b"]),
		MapArea.make(&"B_DOORS", -44, 46, -30, 56, "B Gate", [&"connector"]),
		# east lane (A)
		MapArea.make(&"A_LONG_LOWER", 40, -48, 52, -6, "Rib Hall"),
		MapArea.make(&"A_LONG_UPPER", 36, -6, 56, 24, "A Long"),
		MapArea.make(&"A_SITE", 28, 24, 58, 46, "A Site", [&"site", &"site_a"]),
		MapArea.make(&"A_CT_ENTRY", 30, 46, 44, 56, "A Entry", [&"connector"]),
		# mid
		MapArea.make(&"MID_LOWER", -8, -48, 8, 6, "Lower Mid"),
		MapArea.make(&"MID_DOORS", -8, 6, 8, 18, "Tusk Gate"),
		MapArea.make(&"MID_PLAZA", -16, 18, 16, 34, "Mid"),
		MapArea.make(&"MID_CONNECTOR", -6, 34, 6, 56, "Mid Connector", [&"connector"]),
		MapArea.make(&"A_SHORT", 16, 26, 28, 34, "A Short", [&"connector"]),
		MapArea.make(&"B_CONNECT", -28, 26, -16, 34, "B Connector", [&"connector"]),
		# defender side
		MapArea.make(&"CT_HALL", -44, 56, 44, 66, "Defender Hall", [&"connector"]),
		MapArea.make(&"CT_SPAWN", -14, 56, 14, 72, "Defender Spawn", [&"spawn", &"defenders"]),
	]

	# ------------------------------------------------------------- props --
	# Boxes taller than 1.4 block bot navigation by default; ramps never do. The low cover
	# passes 1 as well, so bots walk around it instead of hopping over.
	map.props = [
		# A site: a stone terrace under a palisade
		MapProp.box(&"a_platform", Vector2(46, 40), Vector3(10, 1.2, 7), 0.0, ROCK, GameEnums.PropKind.PLATFORM).with_model(&"stone_platform_a"),
		MapProp.ramp(&"a_platform_ramp", Vector2(46, 34.5), 6.0, 3.0, 1.2, "+z", ROCK).with_model(&"stone_ramp"),
		MapProp.box(&"a_boulder", Vector2(36, 30), Vector3(3, 2.2, 3), 0.0, ROCK).with_model(&"boulder_large"),
		MapProp.box(&"a_crate_low", Vector2(40.5, 27.5), Vector3(2.5, 1.0, 2.5), 0.0, WOOD, GameEnums.PropKind.COVER, 1).with_model(&"crate_low"),
		MapProp.box(&"a_palisade", Vector2(30, 37), Vector3(2, 2.6, 6), 0.0, WOOD).with_model(&"palisade"),
		MapProp.cylinder(&"a_stump", Vector2(44, 30), 1.0, 1.8, 0.0, WOOD).with_model(&"petrified_stump"),
		# B site: the boneyard
		MapProp.box(&"b_platform", Vector2(-46, 40), Vector3(10, 1.2, 7), 0.0, ROCK, GameEnums.PropKind.PLATFORM).with_model(&"stone_platform_a", 180.0),
		MapProp.ramp(&"b_platform_ramp", Vector2(-46, 34.5), 6.0, 3.0, 1.2, "+z", ROCK).with_model(&"stone_ramp"),
		MapProp.box(&"b_rex_skull", Vector2(-36, 30), Vector3(4, 1.8, 2.5), 0.0, BONE).with_model(&"rex_skull"),
		MapProp.box(&"b_crate_big", Vector2(-50, 29), Vector3(2.5, 2.2, 2.5), 0.0, WOOD).with_model(&"crate_big"),
		MapProp.box(&"b_crate_low", Vector2(-40, 27), Vector3(2.5, 1.0, 2.5), 0.0, WOOD, GameEnums.PropKind.COVER, 1).with_model(&"crate_low", 90.0),
		MapProp.cylinder(&"b_amber", Vector2(-32, 42), 1.0, 1.8, 0.0, WOOD).with_model(&"amber_cluster"),
		# mid: the tusk gate, then a lookout between two giant araucarias
		MapProp.box(&"mid_gate_west", Vector2(-6.5, 12), Vector3(3, 4, 1.5), 0.0, ROCK).with_model(&"gate_stone"),
		MapProp.box(&"mid_gate_east", Vector2(6.5, 12), Vector3(3, 4, 1.5), 0.0, ROCK).with_model(&"gate_stone", 180.0),
		MapProp.box(&"mid_slab", Vector2(3, -14), Vector3(3, 1.0, 3), 0.0, ROCK, GameEnums.PropKind.COVER, 1).with_model(&"slab_low"),
		MapProp.box(&"mid_lookout", Vector2(0, 30), Vector3(8, 1.6, 4), 0.0, ROCK, GameEnums.PropKind.PLATFORM).with_model(&"stone_platform_b"),
		MapProp.ramp(&"mid_lookout_ramp", Vector2(0, 26.5), 5.0, 3.0, 1.6, "+z", ROCK).with_model(&"stone_ramp"),
		MapProp.cylinder(&"mid_tree_west", Vector2(-12, 22), 1.2, 12.0, 0.0, WOOD).with_model(&"tree_pillar"),
		MapProp.cylinder(&"mid_tree_east", Vector2(12, 22), 1.2, 12.0, 0.0, WOOD).with_model(&"tree_pillar", 140.0),
		# long
		MapProp.box(&"long_log_pile", Vector2(46, 4), Vector3(6, 2.4, 4), 0.0, WOOD).with_model(&"log_pile"),
		MapProp.box(&"long_boulder", Vector2(44, -22), Vector3(2.5, 2.2, 2.5), 0.0, ROCK).with_model(&"boulder_medium"),
		MapProp.box(&"long_fallen_trunk", Vector2(52, 12), Vector3(3, 1.0, 6), 0.0, WOOD, GameEnums.PropKind.COVER, 1).with_model(&"log_low"),
		# tunnels
		MapProp.box(&"tunnel_crate_big", Vector2(-46, -30), Vector3(2.5, 2.2, 2.5), 0.0, WOOD).with_model(&"crate_big", 90.0),
		MapProp.box(&"tunnel_slab", Vector2(-49, 2), Vector3(3, 1.0, 3), 0.0, ROCK, GameEnums.PropKind.COVER, 1).with_model(&"slab_low", 90.0),
		MapProp.cylinder(&"tunnel_stump", Vector2(-42, -14), 1.0, 1.8, 0.0, WOOD).with_model(&"petrified_stump", 70.0),
		MapProp.cylinder(&"tunnel_nest", Vector2(-54, -4), 1.45, 0.9, 0.0, WOOD, 1).with_model(&"nest"),
		# connectors and defender side
		MapProp.box(&"a_short_boulder", Vector2(22, 27.5), Vector3(2, 2, 2), 0.0, ROCK).with_model(&"boulder_small"),
		MapProp.box(&"b_connect_boulder", Vector2(-22, 32.5), Vector3(2, 2, 2), 0.0, ROCK).with_model(&"boulder_small", 90.0),
		MapProp.box(&"ct_barricade_west", Vector2(-24, 61), Vector3(4, 1.8, 2), 0.0, WOOD).with_model(&"barricade"),
		MapProp.box(&"ct_barricade_east", Vector2(24, 61), Vector3(4, 1.8, 2), 0.0, WOOD).with_model(&"barricade", 180.0),
		MapProp.box(&"ct_slab", Vector2(0, 62), Vector3(3, 1.0, 3), 0.0, ROCK, GameEnums.PropKind.COVER, 1).with_model(&"slab_low"),
		# attacker spawn
		MapProp.box(&"t_slab_west", Vector2(-20, -64), Vector3(3, 1.0, 3), 0.0, ROCK, GameEnums.PropKind.COVER, 1).with_model(&"slab_low", 180.0),
		MapProp.box(&"t_slab_east", Vector2(20, -64), Vector3(3, 1.0, 3), 0.0, ROCK, GameEnums.PropKind.COVER, 1).with_model(&"slab_low", 90.0),
		MapProp.cylinder(&"t_nest", Vector2(-27.5, -69.5), 1.45, 0.9, 0.0, WOOD, 1).with_model(&"nest", 60.0),
	]

	# ------------------------------------------------------------- decor --
	# No collision, so keep it overhead or ankle-high.
	map.props.append_array([
		MapProp.decor(&"mid_tusks", Vector3(0, 0, 12), &"tusk_arch"),
		MapProp.decor(&"long_ribs", Vector3(46, 0, -34), &"ribcage"),
		MapProp.decor(&"bones_b", Vector3(-40, 0, 43.5), &"bones_scatter", 40.0),
		MapProp.decor(&"bones_b2", Vector3(-54, 0, 33), &"bones_scatter", 160.0),
		MapProp.decor(&"bones_long", Vector3(49, 0, -38), &"bones_scatter", 10.0),
		MapProp.decor(&"bones_tunnel", Vector3(-44, 0, -38), &"bones_scatter", 250.0),
		MapProp.decor(&"rocks_mid", Vector3(-6, 0, -30), &"rocks_scatter"),
		MapProp.decor(&"rocks_mid2", Vector3(6.4, 0, -2), &"rocks_scatter", 120.0),
		MapProp.decor(&"rocks_ramp", Vector3(28, 0, -50), &"rocks_scatter", 200.0),
		MapProp.decor(&"rocks_ramp2", Vector3(-24, 0, -56), &"rocks_scatter", 80.0),
		MapProp.decor(&"rocks_ct", Vector3(38, 0, 64), &"rocks_scatter", 30.0),
		MapProp.decor(&"rocks_a", Vector3(56, 0, 27), &"rocks_scatter", 300.0),
	])

	# ------------------------------------------------- spawns and zones --
	map.attacker_spawns = [
		SpawnPointData.make(-16, -66, PI), SpawnPointData.make(-8, -66, PI),
		SpawnPointData.make(0, -66, PI), SpawnPointData.make(8, -66, PI),
		SpawnPointData.make(16, -66, PI),
	]
	map.defender_spawns = [
		SpawnPointData.make(-10, 68, 0.0), SpawnPointData.make(-5, 68, 0.0),
		SpawnPointData.make(0, 68, 0.0), SpawnPointData.make(5, 68, 0.0),
		SpawnPointData.make(10, 68, 0.0),
	]
	map.attacker_buy_zone = Rect2(Vector2(-30, -72), Vector2(60, 16))
	map.defender_buy_zone = Rect2(Vector2(-14, 56), Vector2(28, 16))

	map.bomb_sites = [
		BombSiteData.make(&"A", 34, 28, 52, 42, Vector3(42, 0, 32)),
		BombSiteData.make(&"B", -52, 28, -34, 42, Vector3(-42, 0, 32)),
	]
	return map
