## Everything drawn over the 3D view: hit markers, damage numbers, where damage came
## from, revealed enemies, objective markers and the sniper scope.
class_name CombatOverlay
extends Control

const NUMBER_SECONDS := 0.9
const HIT_SECONDS := 0.22
const HURT_SECONDS := 1.1

var _numbers: Array[Dictionary] = []
var _hurts: Array[Dictionary] = []
var _hit_time: float = 0.0
var _hit_kill: bool = false
var _hit_head: bool = false
var _scope: float = 0.0
var _vignette: ColorRect
var _pain: float = 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vignette = ColorRect.new()
	_vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vignette.show_behind_parent = true
	var material := ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = """shader_type canvas_item;
uniform float pain = 0.0;
uniform float scope = 0.0;
uniform vec2 aspect = vec2(1.6, 1.0);
void fragment() {
	vec2 p = (UV - 0.5) * aspect;
	float edge = smoothstep(0.32, 0.95, length((UV - 0.5) * 1.35));
	COLOR = vec4(0.55, 0.05, 0.02, edge * pain);
	float r = length(p);
	float black = smoothstep(0.445, 0.452, r) * scope;
	float shade = smoothstep(0.30, 0.45, r) * 0.55 * scope;
	COLOR = mix(COLOR, vec4(0.0, 0.0, 0.0, 1.0), max(black, shade * (1.0 - black)));
}"""
	_vignette.material = material
	add_child(_vignette)
	Events.character_damaged.connect(_on_character_damaged)
	Events.character_died.connect(_on_character_died)

func _on_character_damaged(target, attacker, amount: float, zone, _source: StringName) -> void:
	var player := Game.local_player()
	if player == null:
		return
	if target == player:
		_pain = minf(1.0, _pain + 0.25 + amount / 60.0)
		if attacker != null and attacker != player:
			_hurts.append({"from": attacker.global_position, "time": HURT_SECONDS})
	elif attacker == player:
		_hit_time = HIT_SECONDS
		_hit_kill = false
		_hit_head = zone == GameEnums.HitZone.HEAD
		if not Settings.get_value(&"damage_numbers") or amount < 0.5:
			return
		# Shotgun pellets land together: add them up instead of stacking eight numbers.
		for number in _numbers:
			if number["target"] == target and number["time"] > NUMBER_SECONDS - 0.08:
				number["amount"] += amount
				number["head"] = number["head"] or _hit_head
				return
		_numbers.append({"target": target, "amount": amount, "head": _hit_head, "time": NUMBER_SECONDS,
			"at": target.global_position + Vector3(0, target.current_height + 0.15, 0), "drift": randf_range(-22, 22)})

func _on_character_died(_victim, attacker, _source: StringName, headshot: bool) -> void:
	if attacker == Game.local_player() and attacker != null:
		_hit_time = 0.42
		_hit_kill = true
		_hit_head = headshot

func update(delta: float, scoped: bool, view_model: ViewModel) -> void:
	_scope = move_toward(_scope, 1.0 if scoped else 0.0, delta * 12.0)
	_hit_time = maxf(0.0, _hit_time - delta)
	_pain = maxf(0.0, _pain - delta * 1.1)
	for list: Array in [_numbers, _hurts]:
		for index in range(list.size() - 1, -1, -1):
			list[index]["time"] -= delta
			if list[index]["time"] <= 0.0:
				list.remove_at(index)
	var player := Game.local_player()
	var low := 0.0
	if player != null and player.health.alive:
		low = clampf(1.0 - player.health.health_fraction() / 0.35, 0.0, 1.0) * (0.45 + 0.12 * sin(Time.get_ticks_msec() * 0.005))
	var material := _vignette.material as ShaderMaterial
	material.set_shader_parameter("pain", maxf(_pain * 0.7, low))
	material.set_shader_parameter("scope", _scope)
	material.set_shader_parameter("aspect", Vector2(size.x / maxf(1.0, size.y), 1.0))
	if view_model != null and scoped:
		view_model.visible = false
	queue_redraw()

func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not Game.has_session():
		return
	if _scope > 0.5:
		_draw_scope()
	_draw_markers(camera)
	_draw_numbers(camera)
	_draw_hurts(camera)
	if _hit_time > 0.0:
		_draw_hit()

func _draw_scope() -> void:
	var middle := size * 0.5
	var radius := size.y * 0.45
	var ink := Color(0, 0, 0, 0.92)
	draw_line(middle - Vector2(radius, 0), middle + Vector2(radius, 0), ink, 1.5)
	draw_line(middle - Vector2(0, radius), middle + Vector2(0, radius), ink, 1.5)
	for side in [Vector2.LEFT, Vector2.RIGHT, Vector2.DOWN]:
		draw_line(middle + side * radius * 0.42, middle + side * radius, ink, 5.0)
	for step in range(1, 5):
		var y := middle.y + step * radius * 0.085
		draw_line(Vector2(middle.x - 7, y), Vector2(middle.x + 7, y), ink, 1.5)
	draw_circle(middle, 1.8, UiKit.DANGER)

## Local to this control, or null when behind the camera.
func _project(camera: Camera3D, at: Vector3) -> Variant:
	if camera.is_position_behind(at):
		return null
	return get_global_transform().affine_inverse() * camera.unproject_position(at)

func _draw_markers(camera: Camera3D) -> void:
	var session := Game.session
	var player := Game.local_player()
	if player == null:
		return
	var font := get_theme_font("font", "Heading")
	for enemy in session.characters:
		if enemy.team_id != player.team_id and enemy.health.alive and enemy.is_revealed(session.elapsed):
			var feet = _project(camera, enemy.global_position)
			var top = _project(camera, enemy.global_position + Vector3(0, enemy.current_height + 0.1, 0))
			if feet != null and top != null:
				_draw_brackets(top, feet)
	if session.round_manager.phase == GameEnums.RoundPhase.MATCH_END:
		return
	var bomb := session.bomb
	if bomb.is_planted() or bomb.is_dropped():
		_draw_tag(camera, bomb.position + Vector3(0, 1.1, 0), "BOMB", UiKit.DANGER if bomb.is_planted() else UiKit.AMBER, font, player)
	else:
		for site in session.map_definition.bomb_sites:
			var centre: Vector2 = site.rect.get_center()
			_draw_tag(camera, Vector3(centre.x, 3.2, centre.y), String(site.id), UiKit.AMBER, font, player)

func _draw_brackets(top: Vector2, feet: Vector2) -> void:
	var height := maxf(14.0, feet.y - top.y)
	var box := Rect2(feet.x - height * 0.28, top.y, height * 0.56, height)
	var arm := height * 0.18
	for corner in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
		var at: Vector2 = box.position + box.size * corner
		var inward: Vector2 = Vector2.ONE - corner * 2.0
		draw_line(at, at + Vector2(arm * inward.x, 0), UiKit.DANGER, 2.0)
		draw_line(at, at + Vector2(0, arm * inward.y), UiKit.DANGER, 2.0)

func _draw_tag(camera: Camera3D, at: Vector3, text: String, color: Color, font: Font, player: Character) -> void:
	var screen = _project(camera, at)
	if screen == null:
		return
	# Fades near the crosshair, so it never hides a target.
	var fade := clampf((screen.distance_to(size * 0.5) - 40.0) / 120.0, 0.12, 0.8)
	var tint := Color(color, fade)
	draw_colored_polygon(PackedVector2Array([screen + Vector2(0, -15), screen + Vector2(15, 0), screen + Vector2(0, 15), screen + Vector2(-15, 0)]) \
		if text.length() == 1 else PackedVector2Array([screen + Vector2(-26, -12), screen + Vector2(26, -12), screen + Vector2(26, 12), screen + Vector2(-26, 12)]), tint)
	draw_string(font, screen + Vector2(-30, 7), text, HORIZONTAL_ALIGNMENT_CENTER, 60, 20, Color(UiKit.INK, fade + 0.2))
	draw_string(font, screen + Vector2(-30, 32), "%d m" % int(player.global_position.distance_to(at)), HORIZONTAL_ALIGNMENT_CENTER, 60, 16, Color(UiKit.BONE, fade))

func _draw_numbers(camera: Camera3D) -> void:
	var font := get_theme_font("font", "Number")
	for number in _numbers:
		var screen = _project(camera, number["at"])
		if screen == null:
			continue
		var age: float = 1.0 - number["time"] / NUMBER_SECONDS
		var at: Vector2 = screen + Vector2(number["drift"] * age, -46.0 * (1.0 - pow(1.0 - age, 3.0)))
		var color := Color(UiKit.AMBER if number["head"] else UiKit.BONE, clampf(number["time"] / 0.35, 0.0, 1.0))
		var font_size := 34 if number["head"] else 27
		var text := str(int(round(number["amount"])))
		draw_string_outline(font, at + Vector2(-40, 0), text, HORIZONTAL_ALIGNMENT_CENTER, 80, font_size, 6, Color(0, 0, 0, color.a * 0.8))
		draw_string(font, at + Vector2(-40, 0), text, HORIZONTAL_ALIGNMENT_CENTER, 80, font_size, color)

func _draw_hurts(camera: Camera3D) -> void:
	for hurt in _hurts:
		var away: Vector3 = camera.global_transform.basis.inverse() * (hurt["from"] - camera.global_position)
		var angle := atan2(away.x, -away.z) - PI * 0.5
		draw_arc(size * 0.5, 150.0, angle - 0.26, angle + 0.26, 20, Color(UiKit.DANGER, hurt["time"] / HURT_SECONDS), 9.0, true)

func _draw_hit() -> void:
	var middle := size * 0.5
	var fade := clampf(_hit_time / 0.15, 0.0, 1.0)
	var color := Color(UiKit.DANGER if _hit_kill else (UiKit.AMBER if _hit_head else Color.WHITE), fade)
	var inner := 9.0 + (1.0 - fade) * 5.0
	var outer := inner + (13.0 if _hit_kill else 9.0)
	for diagonal in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
		var way: Vector2 = diagonal.normalized()
		draw_line(middle + way * inner, middle + way * outer, Color(0, 0, 0, fade * 0.6), 5.0)
		draw_line(middle + way * inner, middle + way * outer, color, 2.5)
