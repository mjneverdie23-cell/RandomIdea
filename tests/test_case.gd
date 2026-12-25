## Minimal test framework.
##
## A test file extends TestCase and defines `func test_*()` methods. The runner
## calls each one on a fresh instance, so tests never share state. Every test
## method may `await` - most do, because the simulation advances on physics
## frames.
class_name TestCase
extends Node

var failures: Array[String] = []
var assertions: int = 0
var _current: String = ""

## Seconds of simulation advanced per `step()` call.
const STEP := 1.0 / 64.0

# --------------------------------------------------------------- assertions --
func check(condition: bool, message: String) -> void:
	assertions += 1
	if not condition:
		failures.append("%s: %s" % [_current, message])

func check_equal(actual, expected, message: String) -> void:
	check(actual == expected, "%s (expected %s, got %s)" % [message, expected, actual])

func check_almost(actual: float, expected: float, tolerance: float, message: String) -> void:
	check(absf(actual - expected) <= tolerance,
		"%s (expected %s +/- %s, got %s)" % [message, expected, tolerance, actual])

func check_greater(actual: float, threshold: float, message: String) -> void:
	check(actual > threshold, "%s (expected > %s, got %s)" % [message, threshold, actual])

func check_less(actual: float, threshold: float, message: String) -> void:
	check(actual < threshold, "%s (expected < %s, got %s)" % [message, threshold, actual])

# ------------------------------------------------------------------ helpers --
## Runs `seconds` of simulation. The session ticks itself on physics frames, so
## tests exercise exactly the same path the running game does.
func advance(_session: MatchSession, seconds: float) -> void:
	var ticks := int(round(seconds / STEP))
	for i in ticks:
		await get_tree().physics_frame

## Runs until `predicate` returns true, or the timeout elapses. Returns success.
func advance_until(_session: MatchSession, predicate: Callable, timeout_seconds: float = 30.0) -> bool:
	var ticks := int(round(timeout_seconds / STEP))
	for i in ticks:
		if predicate.call():
			return true
		await get_tree().physics_frame
	return predicate.call()

## Creates a bot-free session for a test. Characters are added by the test.
func make_session(options: Dictionary = {}) -> MatchSession:
	var defaults := {"with_local_player": false, "fill_bots": false, "seed": 4242}
	for key in options:
		defaults[key] = options[key]
	var session := MatchSession.new()
	add_child(session)
	session.configure(defaults)
	return session

## Puts a character at a world position, facing `yaw`.
func place(character: Character, x: float, z: float, y: float = 0.2, yaw: float = 0.0) -> void:
	character.spawn_at(Vector3(x, y, z), yaw)

## Waits until the navigation map answers for this session.
##
## A new region is not usable the moment it is added, and the previous test's region can
## still be answering on its way out. So ask for a real route, and only trust it once it has
## been there for several frames in a row. The engine builds regions on a worker thread, so
## the time limit is real time: the runner squeezes hundreds of ticks into one frame.
func sync_navigation(session: MatchSession) -> RID:
	var map_rid := session.get_world_3d().navigation_map
	var from: Vector3 = session.map_definition.attacker_spawns[0].position
	var to: Vector3 = session.map_definition.defender_spawns[0].position
	var steady := 0
	var deadline := Time.get_ticks_msec() + 5000
	while Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		steady = steady + 1 if NavigationServer3D.map_get_path(map_rid, from, to, true).size() > 1 else 0
		if steady >= 5:
			return map_rid
	check(false, "the navigation map became usable")
	return map_rid

## Points `shooter` at `target`'s centre of mass.
func aim_at(shooter: Character, target: Character) -> void:
	var to_target := target.center_position() - shooter.eye_position()
	shooter.intent.yaw = atan2(-to_target.x, -to_target.z)
	shooter.yaw = shooter.intent.yaw
	var flat := Vector2(to_target.x, to_target.z).length()
	shooter.intent.pitch = atan2(to_target.y, flat)
	shooter.pitch = shooter.intent.pitch

## Freezes round logic (no phase changes, no warmup respawns, no elimination
## checks) so a test can study one mechanic in isolation, and starts ticking.
func pause_rounds(session: MatchSession, combat_enabled: bool = true) -> void:
	session.round_manager.paused = true
	session.combat.combat_enabled = combat_enabled
	session.begin_ticking()

## Fast-forwards through warmup and the buy phase into a live round.
func start_live_round(session: MatchSession) -> void:
	session.start()
	await advance_until(session, func(): return session.round_manager.phase == GameEnums.RoundPhase.BUY, 30.0)
	session.round_manager.skip_phase()
	await advance_until(session, func(): return session.round_manager.phase == GameEnums.RoundPhase.LIVE, 30.0)

## Collects a signal's payloads for later assertions.
func record(target_signal: Signal) -> Array:
	var log: Array = []
	target_signal.connect(func(a = null, b = null, c = null, d = null, e = null, f = null):
		log.append([a, b, c, d, e, f]))
	return log

# --------------------------------------------------------------- runner API --
func run_all() -> Dictionary:
	var results := {"passed": 0, "failed": 0, "names": []}
	for method in get_method_list():
		var name: String = method["name"]
		if not name.begins_with("test_"):
			continue
		_current = name
		var before := failures.size()
		await call(name)
		var ok := failures.size() == before
		results["passed"] += 1 if ok else 0
		results["failed"] += 0 if ok else 1
		results["names"].append({"name": name, "ok": ok})
	return results
