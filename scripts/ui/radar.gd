## Round minimap, drawn from the map's walkable rectangles.
##
## It only shows what the player's team could know: teammates, the bomb once it is seen,
## and enemies that someone can see, that an ability revealed, or that fired a loud gun.
class_name Radar
extends Control

const VIEW_RADIUS := 34.0     ## metres from the centre to the rim
const SCAN_SECONDS := 0.2
const PING_SECONDS := 1.4
const HEARING := 60.0

## character -> seconds the dot stays up
var _contacts: Dictionary = {}
var _scan: float = 0.0
var _heading: float = 0.0
var _origin := Vector2.ZERO
var _scale: float = 1.0
## Whose position the radar is centred on. The HUD moves it while spectating.
var focus: Character

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	var map := Control.new()
	map.name = "Map"
	map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map.draw.connect(_draw_map.bind(map))
	add_child(map)
	Events.weapon_fired.connect(_on_weapon_fired)
	Events.round_started.connect(func(_round): _contacts.clear())

func _draw() -> void:
	draw_circle(size * 0.5, size.x * 0.5, Color(0.05, 0.055, 0.04, 0.80), true, -1.0, true)

func _process(delta: float) -> void:
	if not is_visible_in_tree() or not Game.has_session():
		return
	var player := Game.local_player()
	if player == null:
		return
	if not is_instance_valid(focus):
		focus = player
	for character in _contacts.keys():
		_contacts[character] -= delta
		if _contacts[character] <= 0.0 or not is_instance_valid(character) or not character.health.alive:
			_contacts.erase(character)
	_scan -= delta
	if _scan <= 0.0:
		_scan = SCAN_SECONDS
		_look_around(player)
	_origin = Vector2(focus.global_position.x, focus.global_position.z)
	_heading = focus.yaw if Settings.get_value(&"radar_rotates") else PI
	_scale = size.x * 0.5 / VIEW_RADIUS
	get_child(0).queue_redraw()

func _look_around(player: Character) -> void:
	var session := Game.session
	for enemy in session.characters:
		if enemy.team_id == player.team_id or not enemy.health.alive:
			continue
		if enemy.is_revealed(session.elapsed):
			_contacts[enemy] = SCAN_SECONDS * 1.5
			continue
		if enemy.is_invisible():
			continue
		for mate in session.characters:
			if mate.team_id != player.team_id or not mate.health.alive:
				continue
			var towards: Vector3 = (enemy.center_position() - mate.eye_position()).normalized()
			if mate.look_direction().dot(towards) > 0.55 and session.world.has_line_of_sight(mate, enemy):
				_contacts[enemy] = maxf(_contacts.get(enemy, 0.0), 0.8)
				break

func _on_weapon_fired(character, weapon: Weapon, origin: Vector3, _direction) -> void:
	var player := Game.local_player()
	if player == null or character.team_id == player.team_id or weapon.data.suppressed or weapon.is_melee_weapon():
		return
	if origin.distance_to(player.global_position) < HEARING:
		_contacts[character] = PING_SECONDS

## World X/Z to a point on the radar.
func _place(at: Vector2) -> Vector2:
	return (at - _origin).rotated(_heading) * _scale + size * 0.5

func _draw_map(canvas: Control) -> void:
	# The first draw comes before the first _process, when nobody is being followed yet.
	if not Game.has_session() or Game.local_player() == null or not is_instance_valid(focus):
		return
	var session := Game.session
	var player := Game.local_player()
	for area in session.map_definition.areas:
		var r: Rect2 = area.rect
		canvas.draw_colored_polygon(PackedVector2Array([_place(r.position), _place(Vector2(r.end.x, r.position.y)),
			_place(r.end), _place(Vector2(r.position.x, r.end.y))]), Color("7d775f"))
	var font := get_theme_font("font", "Heading")
	for site in session.map_definition.bomb_sites:
		var centre := _place(site.rect.get_center())
		canvas.draw_circle(centre, 13.0, Color(UiKit.AMBER, 0.28), true, -1.0, true)
		canvas.draw_string(font, centre + Vector2(-20, 8), String(site.id), HORIZONTAL_ALIGNMENT_CENTER, 40, 22, UiKit.AMBER)
	for character in session.characters:
		if character.team_id == player.team_id and character != focus and character.health.alive:
			_dot(canvas, character, UiKit.MOSS)
	for enemy in _contacts:
		if is_instance_valid(enemy):
			_dot(canvas, enemy, UiKit.DANGER, clampf(_contacts[enemy] / 0.4, 0.0, 1.0))
	_draw_bomb(canvas, session, player)
	# You, always in the middle.
	_arrow(canvas, size * 0.5, _heading - focus.yaw, UiKit.BONE, 8.0)

func _dot(canvas: Control, character: Character, color: Color, alpha: float = 1.0) -> void:
	var at := _place(Vector2(character.global_position.x, character.global_position.z))
	var from_centre := at - size * 0.5
	var limit := size.x * 0.5 - 7.0
	if from_centre.length() > limit:
		at = size * 0.5 + from_centre.normalized() * limit
	_arrow(canvas, at, _heading - character.yaw, Color(color, alpha), 6.5)

func _arrow(canvas: Control, at: Vector2, angle: float, color: Color, length: float) -> void:
	var points := PackedVector2Array()
	for corner in [Vector2(0, -1.25), Vector2(0.85, 0.9), Vector2(0, 0.45), Vector2(-0.85, 0.9)]:
		points.append(at + (corner * length).rotated(angle))
	canvas.draw_colored_polygon(points, color)

func _draw_bomb(canvas: Control, session: MatchSession, player: Character) -> void:
	var bomb := session.bomb
	var known: bool = bomb.is_planted() or bomb.is_dropped() or (bomb.carrier != null and bomb.carrier.team_id == player.team_id)
	if not known:
		return
	var world: Vector3 = bomb.carrier.global_position if bomb.carrier != null else bomb.position
	var at := _place(Vector2(world.x, world.z))
	canvas.draw_circle(at + Vector2(0, -9 if bomb.carrier != null else 0), 4.0, UiKit.AMBER, true, -1.0, true)
	if bomb.is_planted():
		canvas.draw_arc(at, 6.0 + fmod(session.elapsed, 1.0) * 14.0, 0, TAU, 32, Color(UiKit.AMBER, 1.0 - fmod(session.elapsed, 1.0)), 2.0, true)
