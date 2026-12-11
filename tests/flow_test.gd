extends Node
## Automated playthrough of Nights 1-2. Run:
##   godot --headless --path . res://tests/flow_test.tscn
## Prints PASS/FAIL lines and quits. Your own save is backed up and restored.

var main: Node
var fails := 0


func _ready() -> void:
	var had_save := FileAccess.file_exists(GameState.SAVE_PATH)
	if had_save:
		DirAccess.copy_absolute(ProjectSettings.globalize_path(GameState.SAVE_PATH), ProjectSettings.globalize_path("user://save_backup.json"))
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	main.curtain.visible = false
	main.no_chaos = true
	GameState.new_game()

	# ---------- Night 1 ----------
	check(main._hint().contains("blur"), "night 1 first hint")
	spot("your_room", "Photo on the wall")
	spot("your_room", "Locked drawer"); code("1931")
	check(GameState.has_item("glasses"), "drawer gives glasses")
	walk(["corridor_2", "corridor_1", "grand_staircase", "lobby"])
	spot("lobby", "Pile of luggage")
	spot("lobby", "Key board"); seq(["12", "23", "21", "9"])
	check(GameState.has_item("key_pool_room"), "key board gives pool key")
	walk(["dining_room"])
	spot("dining_room", "Menu card")
	spot("dining_room", "Your table"); seq(["Soup spoon", "Bread plate", "Teacup", "Flower"])
	check(GameState.flag("memory_table"), "table memory")
	walk(["lobby", "lounge", "pool_room"])
	check(GameState.room == "pool_room", "pool key opens the pool room")
	spot("pool_room", "Mosaic on the floor")
	spot("pool_room", "Four valves"); seq(["Shell", "Fish", "Wave", "Moon"])
	check(GameState.flag("pool_drained"), "valves drain the pool")
	check(main.art.texture != null and main.art.texture.resource_path.ends_with("pool_room__pool_drained.svg"), "drained pool art shows")
	spot("pool_room", "Bottom of the pool")
	check(GameState.has_item("white_feather"), "feather found")
	walk(["lounge", "lobby", "dining_room", "kitchen"])
	spot("kitchen", "Watering can")
	walk(["dining_room", "lobby", "conservatory"])
	spot("conservatory", "Lilies")
	check(GameState.has_item("seed_packet"), "lilies give seeds")
	walk(["lobby", "lift"]); spot("lift", "2")
	walk(["sun_terrace"])
	spot("sun_terrace", "Empty planter")
	check(GameState.flag("memory_garden"), "garden memory")
	walk(["corridor_2", "corridor_1", "kids_playroom"])
	spot("kids_playroom", "Dollhouse attic"); spot("kids_playroom", "Music box")
	check(GameState.flag("memory_musicbox"), "music box memory")
	spot("kids_playroom", "Dollhouse")
	walk(["corridor_1", "grand_staircase", "lobby", "dining_room"])
	spot("dining_room", "Her chair")
	check(GameState.flag("memory_ring"), "ring memory")
	walk(["lobby", "grand_staircase", "corridor_1", "corridor_2", "your_room"])
	spot("your_room", "Bed")
	await get_tree().create_timer(7.0).timeout
	check(GameState.stage == 2, "sleep -> Night 2")

	# ---------- Night 2 ----------
	walk(["corridor_2", "corridor_1", "grand_staircase", "lobby"])
	spot("lobby", "Note at reception")
	walk(["grand_staircase", "corridor_1"])
	spot("corridor_1", "Something on the carpet")
	check(GameState.has_item("cufflink"), "cufflink")
	walk(["grand_staircase", "lobby", "lounge"])
	spot("lounge", "Sofa cushions")
	walk(["pool_room"])
	spot("pool_room", "Wet footprints")
	spot("pool_room", "Drain grate")
	walk(["lounge", "lobby", "dining_room"])
	spot("dining_room", "Empty chair")
	walk(["lobby", "grand_staircase", "corridor_1", "corridor_2"])
	spot("corridor_2", "Code lock on Room 23"); code("742")
	walk(["room_23"])
	check(GameState.room == "room_23", "code opens Room 23")
	spot("room_23", "The rug")
	spot("room_23", "Nightstand")
	spot("room_23", "Under the pillow")
	walk(["corridor_2", "corridor_1", "grand_staircase", "lobby", "music_room"])
	spot("music_room", "Gramophone")
	check(GameState.flag("memory_record"), "gramophone plays")
	walk(["lobby", "lounge"])
	guest("lounge", "Mr László Horváth")
	check(GameState.flag("horvath_talked"), "Horváth talks when shown the cufflink")
	walk(["lobby"])
	spot("lobby", "Switchboard"); seq(["Room 21", "Room 16", "Room 9"])
	check(GameState.flag("heard_call"), "switchboard call")
	walk(["grand_staircase", "corridor_1", "barber_shop"])
	spot("barber_shop", "Appointment book")
	walk(["corridor_1", "lift"]); spot("lift", "B")
	walk(["wine_cellar"]); spot("wine_cellar", "Second rack")
	walk(["basement_hall", "lift"]); spot("lift", "G")
	walk(["dining_room", "kitchen"])
	spot("kitchen", "Cupboard under the sink"); code("1134")
	if GameState.room != "dining_room":
		walk(["dining_room"])
	spot("dining_room", "His table"); seq(["The barber", "The wine cellar", "The kitchen", "The pool"])
	check(GameState.flag("found_route"), "badger route")
	check(GameState.flag("found_glove"), "badger glove")
	walk(["lobby", "lift"]); spot("lift", "2")
	walk(["your_room"])
	spot("your_room", "Bed")
	await get_tree().create_timer(7.0).timeout
	check(GameState.stage == 3, "sleep -> Night 3")

	# ---- Night 3 ----
	check(main._hint().contains("under your door"), "night 3 hint")
	spot("your_room", "Envelope under the door")
	walk(["corridor_2", "corridor_1", "writing_room"])
	spot("writing_room", "Pigeonholes")
	spot("writing_room", "Writing desk"); seq(["Meet me", "in the chapel", "at nine."])
	check(GameState.flag("memory_letter") and GameState.has_item("key_chapel"), "letter memory + chapel key")
	walk(["corridor_1", "chapel"])
	spot("chapel", "Pews")
	check(GameState.flag("keepsake_3") and main.msg.text.contains("3 of 5") == false and main.msg.text.contains("of 5"), "keepsake counted")
	spot("chapel", "Round window")
	spot("chapel", "Candles on the altar"); seq(["Blue", "Rose", "Gold", "White"])
	check(GameState.flag("memory_chapel"), "chapel memory")
	walk(["corridor_1", "writing_room"]); spot("writing_room", "Postcard rack")
	walk(["corridor_1", "games_room"])
	spot("games_room", "Billiard table")
	spot("games_room", "Card table"); seq(["Lisbon", "Paris", "Venice", "Vienna"])
	check(GameState.flag("memory_trip"), "trip memory")
	walk(["corridor_1", "guest_wing", "room_9"])
	spot("room_9", "Owl's diary")
	walk(["guest_wing", "corridor_1", "corridor_2", "sun_terrace"])
	spot("sun_terrace", "Her deckchair"); seq(["A blue scarf"])
	check(GameState.flag("memory_terrace"), "terrace memory")
	walk(["corridor_2", "room_21"])
	spot("room_21", "Mirror"); spot("room_21", "Suitcase")
	check(GameState.flag("memory_mirror"), "mirror memory")
	walk(["corridor_2", "lift"]); spot("lift", "B")

	spot("basement_hall", "Card by the lift")
	walk(["lift"]); spot("lift", "Button panel"); seq(["B", "2", "G", "1"])
	check(GameState.room == "lost_floor", "lift goes to the lost floor")
	spot("lost_floor", "A door with no number")
	check(GameState.flag("memory_lostfloor"), "lost floor memory")
	walk(["lift"]); spot("lift", "2")
	walk(["your_room"])
	await sleep_to(4)

	# ---- Night 4 ----
	spot("your_room", "Porter's key ring")
	walk(["corridor_2", "linen_closet"])
	spot("linen_closet", "Shelves of linen")
	walk(["corridor_2", "lift"]); spot("lift", "B")
	walk(["laundry"]); spot("laundry", "Washing line")
	walk(["basement_hall", "boiler_room"]); spot("boiler_room", "Coal heap")
	walk(["basement_hall", "lift"]); spot("lift", "2")
	walk(["your_room"])
	spot("your_room", "Torn photo frame"); seq(["A grey sleeve", "A white wing", "The pier"])
	check(GameState.flag("memory_photo") and GameState.has_item("key_top"), "photo memory + tower keys")
	walk(["corridor_2", "room_21"]); spot("room_21", "Lipstick on the mirror")
	walk(["corridor_2", "corridor_1", "guest_wing", "room_14"]); spot("room_14", "Letters on the nightstand")
	walk(["guest_wing", "corridor_1", "grand_staircase", "lobby", "lounge"]); spot("lounge", "Fireplace")
	walk(["pool_room"]); spot("pool_room", "Pool tiles")
	walk(["lounge", "lobby", "music_room"])
	spot("music_room", "Piano"); seq(["Always yours,", "when the band", "has gone home,", "and the lights are low."])
	check(GameState.flag("memory_song"), "song memory")
	walk(["lobby", "lift"]); spot("lift", "2")
	walk(["your_room"])
	walk(["corridor_2", "room_23"]); spot("room_23", "Pillow")
	walk(["corridor_2", "top_landing", "observatory"])
	spot("observatory", "Desk")
	walk(["top_landing", "corridor_2", "your_room"])
	spot("your_room", "The photo"); seq(["Her eyes", "Her beak", "Her smile"])
	check(GameState.flag("memory_face"), "face memory")
	walk(["corridor_2", "top_landing", "observatory"])
	spot("observatory", "Star chart")
	spot("observatory", "Telescope"); seq(["Deneb", "Sadr", "Gienah", "Albireo"])
	walk(["top_landing", "corridor_2", "your_room"])
	for i in 5:
		spot("your_room", "Desk lamp")
	check(GameState.flag("memory_shadow"), "shadow memory")
	await sleep_to(5)

	# ---- Night 5 ----
	walk(["corridor_2", "lift"]); spot("lift", "G")
	walk(["music_room"])
	spot("music_room", "Gramophone")
	check(GameState.flag("memory_dance") and GameState.has_item("key_library"), "dance memory + library key")
	walk(["lobby", "dining_room", "kitchen"]); spot("kitchen", "Whistling kettle")
	walk(["dining_room", "lobby", "music_room"])
	walk(["lobby", "library"])
	spot("library", "Armchair by the window")
	walk(["lobby", "lift"]); spot("lift", "2")
	walk(["top_landing", "clock_attic"])
	spot("clock_attic", "The great clock")
	walk(["top_landing", "corridor_2", "your_room"])
	await sleep_to(6)

	# ---- Night 6 ----
	check(GameState.room_state("music_room") == "forgotten", "night 6: rooms forgotten")
	walk(["corridor_2", "lift"]); spot("lift", "G")
	walk(["dining_room", "kitchen"])
	spot("kitchen", "Kettle on the stove")
	walk(["dining_room"])
	spot("dining_room", "Her chair")
	spot("dining_room", "Your table")
	check(main.busy, "ending plays")

	# ---------- every room has art and every door/spot has a click area ----------
	for id in Rooms.DATA:
		var has := ResourceLoader.exists("res://art/rooms/%s.svg" % Rooms.get_room(id).get("art", id))
		check(has, "art for " + id)
		if not has:
			continue
		for d in Rooms.DATA[id].get("doors", []):
			var to: String = d if d is String else d["to"]
			check(not ArtRects.get_rect(id, to).is_empty(), "door rect %s -> %s" % [id, to])
		for s in Rooms.DATA[id].get("spots", []):
			check(not ArtRects.get_rect(id, s["label"]).is_empty() or s.has("rect"), "spot rect %s: %s" % [id, s["label"]])

	print("RESULT: %s (%d failures)" % ["PASS" if fails == 0 else "FAIL", fails])
	if had_save:
		DirAccess.copy_absolute(ProjectSettings.globalize_path("user://save_backup.json"), ProjectSettings.globalize_path(GameState.SAVE_PATH))
	else:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(GameState.SAVE_PATH))
	get_tree().quit()


func sleep_to(n: int) -> void:
	while main.busy:
		await get_tree().create_timer(0.5).timeout
	spot("your_room", "Bed")
	await get_tree().create_timer(7.0).timeout
	check(GameState.stage == n, "sleep -> Night %d" % n)


func check(ok: bool, what: String) -> void:
	if not ok:
		fails += 1
		print("FAIL: ", what, "   (room=", GameState.room, " msg=", main.msg.text, ")")


## Use a visible spot by its label, as if clicked.
func spot(room: String, label: String) -> void:
	check(GameState.room == room, "in %s before '%s'" % [room, label])
	var all: Array = Rooms.get_room(room).get("spots", []).duplicate()
	all.reverse()   # the last spot is on top in the game, so it gets the click
	for s in all:
		if s.get("label") == label and main._spot_visible(s):
			main.run_spot(s)
			return
	check(false, "visible spot '%s' in %s" % [label, room])


## Click a guest (their spots come from scripts/guests.gd).
func guest(room: String, label: String) -> void:
	check(GameState.room == room, "in %s before '%s'" % [room, label])
	for s in Guests.for_room(room):
		if s.get("label") == label and main._spot_visible(s):
			main.run_spot(s)
			return
	check(false, "visible guest '%s' in %s" % [label, room])


func code(c: String) -> void:
	main.code_edit.text = c
	main._submit_code()


func seq(order: Array) -> void:
	for o in order:
		main._pick_sequence(str(o))


## Walk through doors / back arrows, checking each step is possible.
func walk(path: Array) -> void:
	for to in path:
		var r: Dictionary = Rooms.get_room(GameState.room)
		var ok: bool = r.get("back", "") == to
		for d in r.get("doors", []):
			if (d if d is String else d["to"]) == to:
				ok = true
		if not ok:
			check(false, "no way from %s to %s" % [GameState.room, to])
			GameState.room = to
			continue
		if r.get("back", "") == to:
			main.go_to(to)
		else:
			for i in 4:   # night 3 corridors loop: keep walking
				main.try_door(to)
				if GameState.room == to:
					break
		check(GameState.room == to, "entered " + to)
