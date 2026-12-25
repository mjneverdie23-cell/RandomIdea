## The weapon roster and the handling that the newer guns rely on.
extends TestCase

func test_the_roster_is_varied() -> void:
	var names := {}
	var inspirations := {}
	var per_category := {}
	for weapon: WeaponData in Config.weapons.values():
		names[weapon.display_name] = true
		inspirations[weapon.inspired_by] = true
		per_category[weapon.category] = per_category.get(weapon.category, 0) + 1
		check(weapon.description != "", "%s is described" % weapon.id)
		var users := Config.class_ids.filter(func(id): return Config.is_item_allowed_for_class(weapon.id, id))
		check(not users.is_empty(), "somebody can carry %s" % weapon.id)
	check_equal(names.size(), Config.weapons.size(), "every weapon has its own name")
	check_equal(inspirations.size(), Config.weapons.size(), "no two weapons borrow from the same gun")
	for category in ShopSystem.CATEGORY_ORDER:
		if category != GameEnums.WeaponCategory.EQUIPMENT:
			check_greater(per_category.get(category, 0), 1, "%s offers a choice" % ShopSystem.CATEGORY_NAMES[category])

func test_bot_wish_lists_are_buyable() -> void:
	for id in Config.class_ids:
		for item in Config.character_class(id).bot_buy_priority:
			check(Config.weapon(item) != null, "%s wants something that exists: %s" % [id, item])
			check(Config.is_item_allowed_for_class(item, id), "%s may carry %s" % [id, item])

func test_shell_by_shell_reload_fills_up_and_can_be_interrupted() -> void:
	var weapon := Weapon.new(Config.weapon(&"shotgun_maw"))
	weapon.equip_remaining = 0.0
	weapon.ammo_in_mag = 2
	var spare := weapon.reserve_ammo
	check(weapon.start_reload(), "the reload starts")
	for i in 200:
		weapon.update(0.05, false)
	check_equal(weapon.ammo_in_mag, weapon.data.mag_size, "it loads until full")
	check_equal(weapon.reserve_ammo, spare - (weapon.data.mag_size - 2), "each shell came from the reserve")

	weapon.ammo_in_mag = 1
	weapon.start_reload()
	weapon.update(weapon.data.reload_time * 1.05, false)
	check_equal(weapon.ammo_in_mag, 2, "one shell per cycle")
	check(weapon.reloading and weapon.can_interrupt_reload(), "still loading, but ready to fire")
	weapon.consume_shot()
	check(not weapon.reloading, "firing stops the reload")

func test_buying_the_weapon_in_hand_is_refused() -> void:
	var session := make_session({"team_size": 1})
	var buyer := session.add_player("A", &"RANGER", GameEnums.Team.TEAM_ONE)
	session.add_player("D", &"TANK", GameEnums.Team.TEAM_TWO)
	session.start()
	await advance_until(session, func(): return session.round_manager.phase == GameEnums.RoundPhase.BUY, 20.0)
	await advance(session, 0.1)
	buyer.money = 9000
	check_equal(session.shop.buy(buyer, &"rifle_ridgeback"), GameEnums.PurchaseResult.OK, "the first one is sold")
	var left := buyer.money
	check_equal(session.shop.buy(buyer, &"rifle_ridgeback"), GameEnums.PurchaseResult.ALREADY_OWNED, "the second is not")
	check_equal(buyer.money, left, "and costs nothing")
	session.queue_free()

func test_corpses_do_not_stop_bullets() -> void:
	var session := make_session()
	var shooter := session.add_player("Shooter", &"RANGER", GameEnums.Team.TEAM_ONE)
	var front := session.add_player("Front", &"TANK", GameEnums.Team.TEAM_TWO)
	var back := session.add_player("Back", &"TANK", GameEnums.Team.TEAM_TWO)
	pause_rounds(session)
	place(shooter, 0, -30)
	place(front, 0, -24)
	place(back, 0, -18)
	await advance(session, 0.4)
	var ray := func() -> Variant:
		return session.world.raycast(shooter.eye_position(), (back.center_position() - shooter.eye_position()).normalized(), 40.0, [shooter]).get("character")
	check_equal(ray.call(), front, "a living dinosaur is in the way")
	session.combat.apply_damage(front, shooter, 9999.0)
	await advance(session, 0.2)
	check_equal(ray.call(), back, "a dead one is not")
	session.queue_free()

func test_bots_throw_grenades_near_their_target() -> void:
	var session := make_session()
	var bot := session.add_bot("Bot", &"RANGER", GameEnums.Team.TEAM_ONE)
	var victim := session.add_player("Victim", &"TANK", GameEnums.Team.TEAM_TWO)
	pause_rounds(session)
	place(bot, 0, -34)
	place(victim, 0, -14)
	bot.inventory.add_grenade(&"eq_frag")
	var brain: BotBrain = session.bots[0]
	var explosions := record(Events.grenade_exploded)
	await advance(session, 0.3)
	victim.effects.modifiers["invisible"] = true  # out of sight, but remembered
	brain.target = null
	brain.target_last_known = victim.center_position()
	brain._grenade_timer = 0.0
	var thrown := await advance_until(session, func():
		brain.target_last_seen = session.elapsed
		return not explosions.is_empty(), 9.0)
	check(thrown, "the bot threw its Frag Egg")
	if thrown:
		check_less(explosions[0][0].distance_to(victim.center_position()), 8.5, "it went off within reach of the target")
	session.queue_free()
