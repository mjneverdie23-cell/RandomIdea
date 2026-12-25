## Audio.
##
## A cue is a file: `play(&"bomb.beep")` plays `assets/audio/bomb.beep.wav`. To replace
## a sound, overwrite the file (.wav or .ogg). Weapons use `weapon.fire.<weapon id>` and
## fall back to `weapon.fire.rifle_ranger`, so a new gun is audible before it has its own.
##
## The shipped files are synthesised by tools/audio/make_sounds.py.
##
## Cues are bound to game events in `_bind_events`, so adding a sound to an existing
## event is a one-line change.
extends Node

const AUDIO_DIR := "res://assets/audio"
const FLAT_VOICES := 12
const WORLD_VOICES := 28
const FOOTSTEP_VARIANTS := 4

## Volume trims in dB, and how far a positional cue carries in metres.
const VOLUME := {
	&"weapon.reload": -4.0, &"weapon.reload_done": -4.0, &"weapon.shell": -4.0, &"weapon.switch": -8.0,
	&"weapon.dryfire": -6.0, &"hit.flesh": -7.0, &"hit.marker": -14.0, &"hit.headshot": -9.0, &"hit.world": -14.0,
	&"character.hurt": -8.0, &"character.death": -5.0, &"ability.use": -6.0, &"bomb.beep": -8.0,
	&"round.start": -8.0, &"round.win": -8.0, &"round.loss": -8.0, &"match.win": -6.0,
	&"ui.hover": -24.0, &"ui.click": -14.0, &"ui.buy": -8.0, &"ui.error": -12.0,
}
const RANGE := {&"weapon.fire": 130.0, &"grenade.explode": 150.0, &"bomb.explode": 400.0, &"bomb.beep": 60.0}
const DEFAULT_RANGE := 38.0
const SUPPRESSED_RANGE := 34.0

var enabled: bool = true
var _streams: Dictionary = {}
var _flat: Array[AudioStreamPlayer] = []
var _world: Array[AudioStreamPlayer3D] = []
var _flat_index: int = 0
var _world_index: int = 0
var _last_world_hit: int = 0
var _ambience: AudioStreamPlayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if DisplayServer.get_name() == "headless":
		enabled = false
		return
	for i in FLAT_VOICES:
		var player := AudioStreamPlayer.new()
		add_child(player)
		_flat.append(player)
	for i in WORLD_VOICES:
		var player := AudioStreamPlayer3D.new()
		player.bus = &"Effects"
		player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		player.unit_size = 9.0
		player.attenuation_filter_cutoff_hz = 7000.0
		add_child(player)
		_world.append(player)
	_ambience = AudioStreamPlayer.new()
	_ambience.bus = &"Ambience"
	_ambience.volume_db = -10.0
	_ambience.stream = _stream(&"ambience")
	if _ambience.stream is AudioStreamWAV:
		var loop := _ambience.stream as AudioStreamWAV
		loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
		loop.loop_end = int(loop.get_length() * loop.mix_rate)
	add_child(_ambience)
	_ambience.play()
	_bind_events()

## Plays a cue. With a position it comes from that point in the world; without one it
## is an interface sound.
func play(cue: StringName, position: Variant = null, trim_db: float = 0.0, pitch: float = 1.0) -> void:
	_play(cue, cue, position, trim_db, pitch, RANGE.get(cue, DEFAULT_RANGE))

func _play(cue: StringName, family: StringName, position: Variant, trim_db: float, pitch: float, reach: float) -> void:
	if not enabled:
		return
	var stream := _stream(cue)
	if stream == null:
		return
	var volume: float = VOLUME.get(family, 0.0) + trim_db
	if position == null:
		var flat := _flat[_flat_index]
		_flat_index = (_flat_index + 1) % _flat.size()
		flat.bus = &"Effects" if String(cue).begins_with("weapon") or String(cue).begins_with("hit") or \
			String(cue).begins_with("character") else &"Interface"
		flat.stream = stream
		flat.volume_db = volume
		flat.pitch_scale = pitch
		flat.play()
		return
	var camera := get_viewport().get_camera_3d()
	if camera != null and camera.global_position.distance_to(position) > reach:
		return
	var voice := _world[_world_index]
	_world_index = (_world_index + 1) % _world.size()
	voice.global_position = position
	voice.max_distance = reach
	voice.stream = stream
	voice.volume_db = volume
	voice.pitch_scale = pitch
	voice.play()

func _stream(cue: StringName) -> AudioStream:
	if not _streams.has(cue):
		_streams[cue] = null
		for extension in ["ogg", "wav"]:
			var path := "%s/%s.%s" % [AUDIO_DIR, cue, extension]
			if ResourceLoader.exists(path):
				_streams[cue] = load(path)
				break
		if _streams[cue] == null and not String(cue).begins_with("weapon.fire."):
			push_warning("AudioManager: no sound file for '%s'" % cue)
	return _streams[cue]

func _play_shot(character: Node, weapon: Weapon, origin: Vector3) -> void:
	var cue := StringName("weapon.fire.%s" % weapon.data.id)
	if _stream(cue) == null:
		cue = &"weapon.fire.rifle_ranger"
	var is_local: bool = character == Game.local_player()
	var reach: float = SUPPRESSED_RANGE if weapon.data.suppressed else RANGE[&"weapon.fire"]
	_play(cue, &"weapon.fire", null if is_local else origin, -5.0 if is_local else 2.0, randf_range(0.97, 1.03), reach)

## The local player's own sounds are flat, everyone else's come from where they stand.
func _play_on(cue: StringName, character: Node, trim_db: float = 0.0, pitch: float = 1.0) -> void:
	play(cue, null if character == Game.local_player() else character.global_position + Vector3.UP, trim_db, pitch)

func _bind_events() -> void:
	Events.weapon_fired.connect(func(c, weapon, origin, _d): _play_shot(c, weapon, origin))
	Events.weapon_dry_fire.connect(func(c, _w): _play_on(&"weapon.dryfire", c))
	Events.weapon_reload_started.connect(func(c, weapon):
		if not weapon.data.reload_per_round:
			_play_on(&"weapon.reload", c))
	Events.weapon_reload_finished.connect(func(c, weapon):
		_play_on(&"weapon.shell" if weapon.data.reload_per_round else &"weapon.reload_done", c))
	Events.weapon_switched.connect(func(c, _w): _play_on(&"weapon.switch", c))
	Events.weapon_hit.connect(func(_c, _w, point, target, _z, _h):
		# A shotgun lands eight pellets at once; one crack is enough.
		if target == null and Time.get_ticks_msec() - _last_world_hit > 40:
			_last_world_hit = Time.get_ticks_msec()
			play(&"hit.world", point, 0.0, randf_range(0.85, 1.2)))
	Events.footstep.connect(func(c):
		_play_on(StringName("character.step%d" % randi_range(1, FOOTSTEP_VARIANTS)), c,
			-20.0 if c == Game.local_player() else -4.0, randf_range(0.9, 1.1) * (1.55 - c.radius())))

	Events.character_damaged.connect(func(target, attacker, _amount, zone, _source):
		_play_on(&"hit.flesh", target)
		if attacker == Game.local_player() and target != attacker and Settings.get_value(&"hit_sounds"):
			play(&"hit.headshot" if zone == GameEnums.HitZone.HEAD else &"hit.marker")
		if target == Game.local_player():
			play(&"character.hurt", null, 0.0, _voice_pitch(target)))
	Events.character_died.connect(func(victim, _a, _s, _h): _play_on(&"character.death", victim, 0.0, _voice_pitch(victim)))

	Events.ability_used.connect(func(c, _id): _play_on(&"ability.use", c, 0.0, _voice_pitch(c)))
	Events.grenade_exploded.connect(func(position): play(&"grenade.explode", position, 4.0))

	Events.bomb_planted.connect(func(_c, _site, _position): play(&"bomb.plant"))
	Events.bomb_beep.connect(func(_fuse, position): play(&"bomb.beep", position))
	Events.bomb_defused.connect(func(_c): play(&"bomb.defused"))
	Events.bomb_exploded.connect(func(position): play(&"bomb.explode", position, 6.0))

	Events.round_phase_changed.connect(func(phase, _previous, _round):
		if phase == GameEnums.RoundPhase.LIVE:
			play(&"round.start"))
	Events.round_ended.connect(func(_round, winner, _reason, _scores):
		var player = Game.local_player()
		if player != null:
			play(&"round.win" if winner == player.team_id else &"round.loss"))
	Events.match_ended.connect(func(_team, _reason, _scores): play(&"match.win"))
	Events.item_purchased.connect(func(c, _item, _price):
		if c == Game.local_player():
			play(&"ui.buy"))
	Events.purchase_rejected.connect(func(c, _item, _result):
		if c == Game.local_player():
			play(&"ui.error"))

## Big dinosaurs growl low, small ones shriek.
func _voice_pitch(character: Node) -> float:
	return clampf(2.1 - character.radius() * 2.1, 0.75, 1.3) * randf_range(0.95, 1.05)
