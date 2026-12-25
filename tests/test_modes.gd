## Game modes: the data, how it changes the rules, and the 1v1 rules themselves.
extends TestCase

func _solo(options: Dictionary = {}) -> MatchSession:
	options["mode"] = &"SOLO"
	return make_session(options)

func _done(session: MatchSession) -> void:
	session.queue_free()
	Config.set_mode(Config.mode_ids[0])

func test_the_modes_on_offer() -> void:
	check_equal(Config.mode_ids, [&"PVP", &"SOLO"] as Array[StringName], "both modes, in menu order")
	check_equal(Config.mode.id, &"PVP", "5v5 is the default")
	for id in Config.mode_ids:
		var mode: GameModeData = Config.modes[id]
		check(mode.display_name != "" and mode.description != "", "%s is described" % id)
		for property in mode.overrides:
			check(property in Config.game, "%s changes a real rule: %s" % [id, property])
		Config.set_mode(id)
		var rules := Config.game
		check(rules.max_rounds >= rules.rounds_to_win, "%s can be won" % id)
		check_less(rules.switch_sides_after_round, rules.max_rounds, "%s switches sides" % id)
	Config.set_mode(Config.mode_ids[0])

func test_a_mode_never_changes_the_rules_of_another() -> void:
	var before := Config.game.rounds_to_win
	Config.set_mode(&"SOLO")
	check_equal(Config.game.rounds_to_win, 7, "a duel is first to 7")
	Config.set_mode(&"PVP")
	check_equal(Config.game.rounds_to_win, before, "5v5 is what it was")
	check_equal(Config.game.team_size, 5, "with five a side")

func test_each_mode_fills_its_teams() -> void:
	var team := make_session({"mode": &"PVP", "fill_bots": true, "with_local_player": true})
	check_equal(team.characters.size(), 10, "5v5 has ten dinosaurs")
	check_equal(team.bots.size(), 9, "nine of them are bots")
	team.queue_free()
	var duel := _solo({"fill_bots": true, "with_local_player": true})
	check_equal(duel.characters.size(), 2, "1v1 has two")
	check(duel.characters[0].team_id != duel.characters[1].team_id, "on opposite teams")
	_done(duel)

func test_a_solo_opponent_is_not_always_the_same_dinosaur() -> void:
	var seen := {}
	for seed_value in 12:
		var session := _solo({"fill_bots": true, "with_local_player": true, "seed": seed_value})
		seen[session.bots[0].character.class_id] = true
		session.queue_free()
	Config.set_mode(Config.mode_ids[0])
	check_greater(seen.size(), 2, "different seeds bring different opponents")

func test_one_site_is_in_play_and_they_take_turns() -> void:
	var session := _solo()
	var attacker := session.add_player("A", &"RANGER", GameEnums.Team.TEAM_ONE)
	session.add_player("D", &"TANK", GameEnums.Team.TEAM_TWO)
	await start_live_round(session)
	check_equal(session.bomb_sites.size(), 1, "one site")
	check_equal(session.bomb_sites[0].id, &"A", "A first")
	var open: BombSiteData = session.map_definition.bomb_sites[0]
	var closed: BombSiteData = session.map_definition.bomb_sites[1]
	place(attacker, closed.plant_point.x, closed.plant_point.z)
	await advance(session, 0.3)
	check(not session.bomb.can_plant(attacker), "no planting at the other one")
	place(attacker, open.plant_point.x, open.plant_point.z)
	await advance(session, 0.3)
	check(session.bomb.can_plant(attacker), "planting at the one in play")
	session.choose_bomb_sites(2)
	check_equal(session.bomb_sites[0].id, &"B", "B in the second round")
	session.choose_bomb_sites(3)
	check_equal(session.bomb_sites[0].id, &"A", "and back to A")
	_done(session)
	var team := make_session({"mode": &"PVP"})
	team.choose_bomb_sites(2)
	check_equal(team.bomb_sites.size(), 2, "5v5 keeps both sites open")
	team.queue_free()

func test_a_duel_gives_both_players_the_same_money_every_round() -> void:
	var session := _solo()
	var one := session.add_player("One", &"RANGER", GameEnums.Team.TEAM_ONE)
	var two := session.add_player("Two", &"TANK", GameEnums.Team.TEAM_TWO)
	await start_live_round(session)
	check_equal(one.money, two.money, "level at the start")
	one.money = 100
	two.money = 900
	session.combat.apply_damage(two, one, 9999.0)
	await advance_until(session, func(): return session.round_manager.phase == GameEnums.RoundPhase.BUY, 15.0)
	check_equal(one.money, Config.game.starting_money, "the winner is topped up")
	check_equal(two.money, Config.game.starting_money, "so is the loser")
	_done(session)

func test_a_duel_cannot_end_in_a_draw() -> void:
	var session := _solo()
	session.add_player("One", &"RANGER", GameEnums.Team.TEAM_ONE)
	session.add_player("Two", &"TANK", GameEnums.Team.TEAM_TWO)
	var result := {}
	for round_index in 13:
		result = session.match_manager.record_round_result(round_index % 2, GameEnums.RoundEndReason.TIME_EXPIRED)
		check_equal(result["match_over"], round_index == 12, "round %d" % (round_index + 1))
	check_equal(session.match_manager.winning_team, GameEnums.Team.TEAM_ONE, "the thirteenth round decides 6-6")
	_done(session)

func test_two_bots_play_a_whole_duel() -> void:
	var session := _solo({"fill_bots": true, "seed": 3})
	Config.game.rounds_to_win = 3
	Config.game.switch_sides_after_round = 2
	Config.game.max_rounds = 5
	Config.game.warmup_duration = 1.0
	Config.game.buy_duration = 2.0
	Config.game.round_end_duration = 1.0
	session.start()
	var finished := await advance_until(session,
		func(): return session.round_manager.phase == GameEnums.RoundPhase.MATCH_END, 400.0)
	check(finished, "the duel reached a result")
	check(session.match_manager.winning_team >= 0, "with a winner")
	_done(session)
