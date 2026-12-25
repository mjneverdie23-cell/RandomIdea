## The heads-up display.
##
## A pure consumer: it reads simulation state and listens to events, and never writes
## anything back. Layout lives in scenes/ui/hud.tscn, looks in assets/ui/theme.tres.
extends CanvasLayer

const KILL_FEED_LIFETIME := 6.0
const KILL_FEED_MAX := 6
const DESIGN_SIZE := Vector2(1600, 900)

@onready var root: Control = $Root
@onready var overlay: CombatOverlay = $Overlay
@onready var crosshair: Crosshair = $Crosshair
@onready var radar: Radar = %Radar
@onready var area_label: Label = %Area
@onready var kill_feed: BoxContainer = %KillFeed

var show_debug: bool = false
var player_controller: PlayerController
var _banner_timer: float = 0.0
var _feed: Array[Dictionary] = []
var _pips: Dictionary = {}
var _ability_chips: Array[Dictionary] = []
var _slot_rows: Dictionary = {}
var _slots_shown: String = ""

func _ready() -> void:
	%HealthIcon.texture = UiKit.icon("health")
	%ArmorIcon.texture = UiKit.icon("armor")
	Events.kill_feed.connect(_on_kill_feed)
	Events.round_ended.connect(_on_round_ended)
	Events.round_phase_changed.connect(_on_phase_changed)
	Events.sides_switched.connect(func(_rounds): show_banner("Sides switched", "Money and gear are reset.", UiKit.AMBER, 4.0))
	Events.bomb_planted.connect(func(_character, site, _position): show_banner("Amber Charge planted", "Site %s" % site, UiKit.AMBER, 2.4))
	Events.purchase_rejected.connect(func(character, _item, result):
		# With the buy menu open, the menu itself says why.
		if character == Game.local_player() and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			show_banner("Cannot buy", GameEnums.PURCHASE_RESULT_TEXT.get(result, "").capitalize(), UiKit.DANGER, 1.4))
	Settings.changed.connect(func(key: StringName, _value):
		if key in [&"hud_scale", &"team_colors"]:
			_layout())
	get_viewport().size_changed.connect(_layout)
	_layout()

## HUD size is a player setting: the whole layer is laid out smaller or larger.
func _layout() -> void:
	var factor: float = Settings.get_value(&"hud_scale")
	root.scale = Vector2.ONE * factor
	root.size = get_viewport().get_visible_rect().size / factor
	_pips.clear()
	_slots_shown = ""

func _process(delta: float) -> void:
	if not visible or not Game.has_session():
		return
	var session := Game.session
	_update_top_bar(session)
	_update_objective(session)
	var player := Game.local_player()
	if player != null:
		_update_vitals(player)
		_update_weapon(player)
		_update_abilities(player)
		_update_interaction(player, session.bomb)
		_update_view(player, delta)
		var area := session.map_definition.area_at(radar.focus.global_position if is_instance_valid(radar.focus) else player.global_position)
		area_label.text = area.label if area != null else ""
	radar.visible = Settings.get_value(&"radar")
	area_label.visible = radar.visible
	_tick_timers(delta)
	%Fps.visible = Settings.get_value(&"show_fps")
	if %Fps.visible:
		%Fps.text = "%d fps" % Engine.get_frames_per_second()
	%Debug.visible = show_debug
	if show_debug:
		%Debug.text = _debug_text(session)

# ----------------------------------------------------------------- top bar --
func _update_top_bar(session: MatchSession) -> void:
	var parts := [[%NameOne, %ScoreOne, %PipsOne, %BarOne], [%NameTwo, %ScoreTwo, %PipsTwo, %BarTwo]]
	for id in 2:
		var team := session.teams.get_team(id)
		parts[id][0].text = "%s   %s" % [team.name, "ATTACK" if team.side == GameEnums.Side.ATTACKERS else "DEFEND"]
		parts[id][1].text = str(team.score)
		parts[id][3].color = Settings.team_color(id)
		_update_pips(parts[id][2], session.teams.members_of(id))
	var rounds := session.round_manager
	var remaining := int(ceilf(maxf(0.0, rounds.time_remaining())))
	var planted := session.bomb.is_planted()
	var urgent := remaining <= 10 and rounds.phase == GameEnums.RoundPhase.LIVE
	%BombIcon.visible = planted
	%Time.visible = not planted
	%Time.text = "%d:%02d" % [remaining / 60, remaining % 60]
	%Time.modulate = UiKit.DANGER if urgent else Color.WHITE
	%BombIcon.modulate = UiKit.DANGER.lerp(UiKit.AMBER, 0.5 + 0.5 * sin(session.elapsed * 9.0))
	%Round.text = "Warmup" if rounds.phase == GameEnums.RoundPhase.WARMUP else "Round %d" % session.match_manager.round_number

## A portrait per player, dark once they are down.
func _update_pips(holder: BoxContainer, members: Array) -> void:
	var made: Array = _pips.get(holder, [])
	if made.size() != members.size():
		UiKit.clear(holder)
		made = []
		for i in members.size():
			var chip := PanelContainer.new()
			chip.theme_type_variation = &"HudChip"
			chip.add_child(UiKit.picture(null, Vector2(36, 36)))
			holder.add_child(chip)
			made.append(chip)
		_pips[holder] = made
	for i in members.size():
		var member: Character = members[i]
		var picture: TextureRect = made[i].get_child(0)
		picture.texture = UiKit.class_portrait(member.class_id)
		picture.modulate = Color.WHITE if member.health.alive else Color(0.25, 0.22, 0.2, 0.55)
		made[i].self_modulate = Color.WHITE if member.health.alive else Color(1, 1, 1, 0.5)

func _update_objective(session: MatchSession) -> void:
	var bomb := session.bomb
	var player := Game.local_player()
	var text := ""
	var alarm := false
	match session.round_manager.phase:
		GameEnums.RoundPhase.BUY:
			text = "[%s] Buy menu" % UiKit.key_text(&"toggle_shop")
			if session.bomb_sites.size() == 1:
				text = "Site %s this round   %s" % [_site_names(session, ""), text]
		GameEnums.RoundPhase.WARMUP: text = "Warmup"
		GameEnums.RoundPhase.LIVE:
			var attacking: bool = player != null and session.teams.side_of(player.team_id) == GameEnums.Side.ATTACKERS
			if bomb.is_planted():
				alarm = true
				if bomb.defusing != null:
					text = "%s is defusing" % bomb.defusing.character_name
				else:
					text = "Guard the charge at %s" % bomb.site_id if attacking else "Defuse the charge at %s" % bomb.site_id
			elif not attacking:
				text = "Defend %s %s" % ["site" if session.bomb_sites.size() == 1 else "sites", _site_names(session, "and")]
			elif bomb.is_dropped():
				text = "The charge is on the ground"
			elif player.inventory.has_bomb:
				text = "You carry the charge. Plant it at %s" % _site_names(session, "or")
			else:
				text = "Escort %s to %s" % [(bomb.carrier.character_name if bomb.carrier != null else "the charge"),
					"a site" if session.bomb_sites.size() > 1 else _site_names(session, "or")]
	%Objective.text = text
	%Objective.modulate = UiKit.AMBER if alarm else Color.WHITE
	%ObjectivePanel.visible = text != ""

func _site_names(session: MatchSession, joiner: String) -> String:
	return (" %s " % joiner).join(session.bomb_sites.map(func(site): return String(site.id)))

# ------------------------------------------------------------------ player --
func _update_vitals(player: Character) -> void:
	%Portrait.texture = UiKit.class_portrait(player.class_id)
	%Portrait.modulate = Color.WHITE if player.health.alive else Color(0.3, 0.28, 0.26)
	var fraction: float = player.health.health_fraction()
	%Health.text = str(int(ceilf(player.health.health)))
	%Health.modulate = UiKit.DANGER if fraction < 0.3 else Color.WHITE
	%HealthBar.value = fraction * 100.0
	%HealthBar.modulate = UiKit.DANGER.lerp(UiKit.MOSS, clampf(fraction * 1.3 - 0.2, 0.0, 1.0))
	%Armor.text = str(int(ceilf(player.health.armor)))
	%ArmorIcon.texture = UiKit.icon("helmet" if player.health.has_helmet else "armor")
	%ArmorIcon.modulate = Color(UiKit.BONE, 1.0 if player.health.armor > 0 else 0.35)

func _update_weapon(player: Character) -> void:
	var weapon := player.inventory.active_weapon()
	%Money.text = UiKit.money(player.money)
	if weapon == null:
		return
	%Ammo.text = "" if weapon.has_infinite_ammo() else str(weapon.ammo_in_mag)
	%Reserve.text = "" if weapon.has_infinite_ammo() else "/ %d" % weapon.reserve_ammo
	%Ammo.modulate = UiKit.DANGER if not weapon.has_infinite_ammo() and weapon.ammo_in_mag <= weapon.data.mag_size * 0.2 else Color.WHITE
	%WeaponName.text = weapon.display_name()
	%ReloadBar.visible = weapon.reloading
	if weapon.reloading:
		%ReloadBar.value = weapon.reload_fraction() * 100.0
	_update_slots(player)

## Carried items, listed above the ammo with the key that draws each one.
func _update_slots(player: Character) -> void:
	var inventory := player.inventory
	var items := []
	for entry in [[GameEnums.WeaponSlot.PRIMARY, &"slot_primary"], [GameEnums.WeaponSlot.SECONDARY, &"slot_secondary"], [GameEnums.WeaponSlot.MELEE, &"slot_melee"]]:
		var carried := inventory.weapon_in(entry[0])
		if carried != null:
			items.append([carried.id(), UiKit.key_text(entry[1]), inventory.active_slot == entry[0], ""])
	if inventory.total_grenades() > 0:
		items.append([&"eq_frag", UiKit.key_text(&"throw_grenade"), false, "x%d" % inventory.total_grenades()])
	if inventory.has_defuse_kit:
		items.append([&"eq_defuser", UiKit.key_text(&"use"), false, ""])
	if inventory.has_bomb:
		items.append([&"bomb", UiKit.key_text(&"drop_bomb"), false, "drop"])
	var signature := str(items)
	if signature == _slots_shown:
		return
	_slots_shown = signature
	UiKit.clear(%Slots)
	for item in items:
		var texture := UiKit.item_art(item[0])
		var width := minf(120.0, 32.0 * texture.get_width() / texture.get_height())
		var art := UiKit.picture(texture, Vector2(width, 32), Color(UiKit.BONE, 1.0 if item[2] else 0.45))
		art.material = UiKit.silhouette()
		var note := UiKit.label(item[3], &"Muted")
		note.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var row := UiKit.row(8, [note, art, _key_cap(item[1], item[2])])
		row.alignment = BoxContainer.ALIGNMENT_END
		%Slots.add_child(row)

func _key_cap(text: String, lit: bool) -> Control:
	var cap := PanelContainer.new()
	cap.theme_type_variation = &"KeyCapPanel"
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cap.modulate = UiKit.AMBER if lit else Color(1, 1, 1, 0.55)
	cap.custom_minimum_size.x = 24
	var label := UiKit.label(text, &"KeyCap")
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.add_child(label)
	return cap

func _update_abilities(player: Character) -> void:
	var described := player.abilities.describe()
	if _ability_chips.size() != described.size():
		UiKit.clear(%Abilities)
		_ability_chips.clear()
		for i in described.size():
			_ability_chips.append(_make_ability_chip())
	var actions := [&"ability_primary", &"ability_secondary"]
	for index in described.size():
		var ability: Dictionary = described[index]
		var chip := _ability_chips[index]
		var ready: bool = ability["ready"]
		var waiting: float = ability["cooldown_remaining"]
		chip["icon"].texture = UiKit.item_art(ability["id"])
		chip["icon"].modulate = UiKit.AMBER if ready else Color(UiKit.BONE, 0.35)
		chip["name"].text = ability["name"]
		chip["key"].text = UiKit.key_text(actions[index]) if index < actions.size() else ""
		chip["time"].text = str(int(ceilf(waiting))) if waiting > 0.0 else ""
		chip["sweep"].value = 100.0 * waiting / maxf(0.01, ability["cooldown"])

func _make_ability_chip() -> Dictionary:
	var panel := PanelContainer.new()
	panel.theme_type_variation = &"HudPanel"
	panel.custom_minimum_size = Vector2(64, 64)
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var icon := UiKit.picture(null, Vector2(44, 44))
	var sweep := TextureProgressBar.new()
	sweep.texture_progress = CombatEffects._radial_texture("ui_disc", [0.0, 0.97, 1.0], [Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	sweep.nine_patch_stretch = true
	sweep.fill_mode = TextureProgressBar.FILL_COUNTER_CLOCKWISE
	sweep.tint_progress = Color(0, 0, 0, 0.45)
	sweep.step = 0.1
	sweep.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var time := UiKit.label("", &"Heading")
	time.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	time.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	time.add_theme_constant_override("outline_size", 6)
	time.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	for node in [icon, sweep, time]:
		panel.add_child(node)
	var name := UiKit.label("", &"Caption")
	var key := UiKit.label("", &"KeyCap")
	var cap := PanelContainer.new()
	cap.theme_type_variation = &"KeyCapPanel"
	cap.add_child(key)
	var line := UiKit.row(6, [cap, name])
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	%Abilities.add_child(UiKit.column(4, [panel, line]))
	return {"icon": icon, "sweep": sweep, "time": time, "name": name, "key": key}

func _update_interaction(player: Character, bomb: BombSystem) -> void:
	var key := UiKit.key_text(&"use")
	var text := ""
	var progress := -1.0
	if bomb.planting == player:
		text = "Planting"
		progress = bomb.plant_progress
	elif bomb.defusing == player:
		text = "Defusing with a kit" if player.inventory.has_defuse_kit else "Defusing"
		progress = bomb.defuse_progress
	elif bomb.can_plant(player):
		text = "Hold [%s] to plant" % key
	elif bomb.can_defuse(player):
		text = "Hold [%s] to defuse" % key
	elif bomb.can_pick_up(player):
		text = "Hold [%s] to pick up the charge" % key
	%Interaction.visible = text != ""
	%InteractionLabel.text = text
	%InteractionBar.visible = progress >= 0.0
	%InteractionBar.value = progress * 100.0

func _update_view(player: Character, delta: float) -> void:
	if player_controller == null or not is_instance_valid(player_controller):
		return
	var weapon := player.inventory.active_weapon()
	var alive: bool = player.health.alive
	var scoped: bool = alive and player_controller.view_model.is_scoped()
	overlay.update(delta, scoped, player_controller.view_model)
	# Aimed guns use their own sights. Snipers get no crosshair until they aim.
	var hidden: bool = not alive or scoped or (weapon != null and (weapon.data.scoped or player_controller.view_model.ads_blend > 0.6))
	crosshair.visible = not hidden
	if crosshair.visible and weapon != null:
		var degrees: float = Game.session.combat.compute_spread(player, weapon)
		var pixels := tan(deg_to_rad(degrees)) / tan(deg_to_rad(player_controller.camera.fov) * 0.5) * crosshair.size.y * 0.5
		crosshair.set_spread(lerpf(crosshair.spread_pixels, minf(pixels, 90.0), minf(1.0, delta * 18.0)))
	var watched := player_controller.spectated()
	radar.focus = watched if watched != null else player
	%Spectating.visible = not alive
	if not alive:
		%SpectateLabel.text = "Watching %s   [%s] next" % [watched.character_name, UiKit.key_text(&"fire")] if watched != null else "You are down. The next round starts soon."

# --------------------------------------------------------------- transient --
func _on_kill_feed(attacker_name: String, attacker_team: int, victim_name: String,
		victim_team: int, source: StringName, headshot: bool) -> void:
	var row := UiKit.row(9)
	if attacker_team >= 0 and attacker_name != victim_name:
		row.add_child(UiKit.label(attacker_name, &"", _team_tint(attacker_team)))
	var art := UiKit.picture(UiKit.item_art(source), Vector2(74, 24), UiKit.BONE)
	art.material = UiKit.silhouette()
	row.add_child(art)
	if headshot:
		row.add_child(UiKit.picture(UiKit.icon("headshot"), Vector2(22, 22), UiKit.AMBER))
	row.add_child(UiKit.label(victim_name, &"", _team_tint(victim_team)))
	var strip := PanelContainer.new()
	strip.theme_type_variation = &"HudChip"
	strip.size_flags_horizontal = Control.SIZE_SHRINK_END
	strip.add_child(row)
	var player := Game.local_player()
	if player != null and player.character_name in [attacker_name, victim_name]:
		var mine: StyleBoxFlat = UiKit.THEME.get_stylebox("panel", "HudChip").duplicate()
		mine.set_border_width_all(2)
		mine.border_color = UiKit.AMBER if attacker_name == player.character_name else UiKit.DANGER
		strip.add_theme_stylebox_override("panel", mine)
	kill_feed.add_child(strip)
	_feed.append({"node": strip, "life": KILL_FEED_LIFETIME})
	while _feed.size() > KILL_FEED_MAX:
		_feed.pop_front()["node"].queue_free()

func _team_tint(team: int) -> Color:
	return Settings.team_color(team).lightened(0.15) if team in [GameEnums.Team.TEAM_ONE, GameEnums.Team.TEAM_TWO] else UiKit.BONE

func _on_round_ended(_round: int, winning_team: int, reason: GameEnums.RoundEndReason, _scores: Dictionary) -> void:
	var player := Game.local_player()
	var won: bool = player != null and winning_team == player.team_id
	show_banner("Round won" if won else "Round lost", GameEnums.round_end_text(reason), UiKit.AMBER if won else UiKit.DANGER, 3.5)

func _on_phase_changed(phase: GameEnums.RoundPhase, _previous, round_number: int) -> void:
	if phase == GameEnums.RoundPhase.LIVE:
		show_banner("Round %d" % round_number, "", UiKit.BONE, 1.3)
	elif phase == GameEnums.RoundPhase.BUY:
		hide_banner()

func show_banner(title: String, reason: String, color: Color, seconds: float) -> void:
	%Banner.visible = true
	%BannerTitle.text = title
	%BannerTitle.modulate = color
	%BannerReason.text = reason
	%BannerReason.visible = reason != ""
	_banner_timer = seconds

func hide_banner() -> void:
	%Banner.visible = false
	_banner_timer = 0.0

func _tick_timers(delta: float) -> void:
	if _banner_timer > 0.0:
		_banner_timer -= delta
		%Banner.modulate.a = clampf(_banner_timer / 0.25, 0.0, 1.0)
		if _banner_timer <= 0.0:
			hide_banner()
	for index in range(_feed.size() - 1, -1, -1):
		var entry := _feed[index]
		entry["life"] -= delta
		entry["node"].modulate.a = clampf(entry["life"] / 0.5, 0.0, 1.0)
		if entry["life"] <= 0.0:
			entry["node"].queue_free()
			_feed.remove_at(index)

func _debug_text(session: MatchSession) -> String:
	var player := Game.local_player()
	var lines := PackedStringArray()
	lines.append("%d fps   phase %s   round %d   bomb %s" % [
		Engine.get_frames_per_second(), GameEnums.RoundPhase.keys()[session.round_manager.phase],
		session.match_manager.round_number, GameEnums.BombState.keys()[session.bomb.state]])
	if player != null:
		lines.append("position %.0f, %.0f, %.0f" % [player.global_position.x, player.global_position.y, player.global_position.z])
	for brain in session.bots.slice(0, 5):
		lines.append("%s: %s" % [brain.character.character_name, BotBrain.Goal.keys()[brain.goal]])
	return "\n".join(lines)
