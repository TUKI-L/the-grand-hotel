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
	GameState.new_game()

	# ---------- Night 1 ----------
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
	walk(["basement_hall", "lift"])
	spot("lift", "2")
	walk(["your_room"])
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
	walk(["lobby", "lift"])
	spot("lift", "2")
	walk(["your_room"])
	spot("your_room", "Bed")
	await get_tree().create_timer(7.0).timeout
	check(GameState.stage == 3, "sleep -> Night 3")

	# ---------- every room has art and every door/spot has a click area ----------
	for id in Rooms.DATA:
		var has := ResourceLoader.exists("res://art/rooms/%s.svg" % id)
		check(has, "art for " + id)
		if not has:
			continue
		for d in Rooms.DATA[id].get("doors", []):
			var to: String = d if d is String else d["to"]
			check(not ArtRects.get_rect(id, to).is_empty(), "door rect %s -> %s" % [id, to])
		for s in Rooms.DATA[id].get("spots", []):
			check(not ArtRects.get_rect(id, s["label"]).is_empty(), "spot rect %s: %s" % [id, s["label"]])

	print("RESULT: %s (%d failures)" % ["PASS" if fails == 0 else "FAIL", fails])
	if had_save:
		DirAccess.copy_absolute(ProjectSettings.globalize_path("user://save_backup.json"), ProjectSettings.globalize_path(GameState.SAVE_PATH))
	else:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(GameState.SAVE_PATH))
	get_tree().quit()


func check(ok: bool, what: String) -> void:
	if not ok:
		fails += 1
		print("FAIL: ", what, "   (room=", GameState.room, " msg=", main.msg.text, ")")


## Use a visible spot by its label, as if clicked.
func spot(room: String, label: String) -> void:
	check(GameState.room == room, "in %s before '%s'" % [room, label])
	for s in Rooms.get_room(room).get("spots", []):
		if s.get("label") == label and main._spot_visible(s):
			main.run_spot(s)
			return
	check(false, "visible spot '%s' in %s" % [label, room])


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
			main.try_door(to)
		check(GameState.room == to, "entered " + to)
