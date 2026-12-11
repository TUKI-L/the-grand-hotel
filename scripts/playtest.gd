extends CanvasLayer
## PLAYTEST MOD: N = skip the next mission, M = skip the whole night.
## Press B (for "bug") anywhere to save a bug report:
## a screenshot + everything needed to debug + the tester's comment,
## in a "playtest_reports" folder next to the game.
## To remove the mod: delete this file and the "Playtest=" line under [autoload] in project.godot.

const KEY := KEY_B
const HISTORY := 30   # how many recent rooms / messages to remember

var panel: PanelContainer
var comment: TextEdit
var info: Label
var shot: Image
var started := Time.get_ticks_msec()
var rooms_seen: Array[String] = []
var messages: Array[String] = []
var last_room := ""
var last_msg := ""


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build_panel()
	# headless test: godot --path . -- --report-test  -> saves one report and quits
	if "--report-test" in OS.get_cmdline_user_args():
		await get_tree().create_timer(1.5).timeout
		_open()
		comment.text = "automatic test report"
		_save()
		get_tree().quit()
	# headless test: -- --skip-test  -> skips every mission of nights 1-6, checks each one got done
	if "--skip-test" in OS.get_cmdline_user_args():
		await get_tree().process_frame
		GameState.new_game()
		var bad := 0
		for night in range(1, 7):
			GameState.stage = night
			for g in _goals():
				_complete(g)
				if not GameState.flag(g):
					bad += 1
					print("NOT DONE: night %d %s" % [night, g])
			print("night %d ok, items: %s" % [night, ", ".join(GameState.inventory)])
		print("SKIP TEST: %s" % ("PASS" if bad == 0 else "FAIL"))
		GameState.new_game()
		get_tree().quit()


## Remember where the player went and what the game said, for the report.
func _process(_delta: float) -> void:
	var t := "%s  " % _clock()
	if GameState.room != last_room:
		last_room = GameState.room
		_push(rooms_seen, t + "Night %d: %s" % [GameState.stage, last_room])
	var main := get_tree().current_scene
	if main and "msg" in main and main.msg is Label and main.msg.text != last_msg:
		last_msg = main.msg.text
		if last_msg != "":
			_push(messages, t + last_msg)


func _push(list: Array[String], s: String) -> void:
	list.append(s)
	if list.size() > HISTORY:
		list.pop_front()


func _input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	if panel.visible:
		if key.keycode == KEY_ESCAPE:
			_close()
			get_viewport().set_input_as_handled()
		return
	# not while the player is typing a code
	if get_viewport().gui_get_focus_owner() is LineEdit:
		return
	var main := get_tree().current_scene
	if main == null or not main.has_method("refresh") or main.busy or main.curtain.visible:
		return
	if key.keycode != KEY and main.title_box.get_child_count() > 0:
		return   # skipping only once you're in the game
	match key.keycode:
		KEY:
			_open()
		KEY_N:
			var goal := _next_goal()
			if goal == "":
				main.say("[playtest] Nothing left tonight. Go to bed, or press M.")
			else:
				_complete(goal)
				main.say("[playtest] Skipped: %s" % goal)
		KEY_M:
			if GameState.stage >= GameState.MAX_STAGE:
				main.say("[playtest] This is the last night. Sit at your table in the dining room.")
			else:
				var goal := _next_goal()
				while goal != "":
					_complete(goal)
					goal = _next_goal()
				main._sleep()
		_:
			return
	get_viewport().set_input_as_handled()


# ---------- skipping ----------

func _goals() -> Array:
	if GameState.stage >= 6:
		return ["tea_made", "feather_laid"]
	return Rooms.STAGE_GOALS.get(GameState.stage, [])


func _next_goal() -> String:
	for g in _goals():
		if not GameState.flag(g):
			return g
	return ""


## Do a mission as if it was played: every step leading to it (from Rooms.HINTS)
## gets its flag, and the items those spots give or take are given or taken.
func _complete(goal: String) -> void:
	var other_goals := {}
	for night in Rooms.STAGE_GOALS:
		if night != GameState.stage:
			for g in Rooms.STAGE_GOALS[night]:
				other_goals[g] = true
	var steps: Array = []
	var gi := -1
	for i in Rooms.HINTS.size():
		if Rooms.HINTS[i][0] == goal:
			gi = i
	for i in range(gi, -1, -1):
		var step: String = Rooms.HINTS[i][0]
		if other_goals.has(step):
			break
		steps.push_front(step)
	if gi < 0:
		steps = [goal]
	for step in steps:
		if GameState.flag(step):
			continue
		for a in _actions_setting(step):
			match a.get("do", ""):
				"give": GameState.give(a["item"])
				"take": GameState.take(a["item"])
				"unlock": GameState.unlock(a["room"])
				"flag": GameState.set_flag(a["flag"])
		GameState.set_flag(step)
	GameState.save_game()
	get_tree().current_scene.refresh()


## All the actions of the spot (tonight) that sets this flag, including what a code/sequence does.
func _actions_setting(flag: String) -> Array:
	for id in Rooms.DATA:
		for s in Rooms.get_room(id).get("spots", []):
			var st: Array = s.get("stages", [1, GameState.MAX_STAGE])
			if GameState.stage < st[0] or GameState.stage > st[1]:
				continue
			var acts := _flatten(s.get("do", []))
			for a in acts:
				if a.get("do", "") == "flag" and a.get("flag", "") == flag:
					return acts
	return []


func _flatten(actions: Array) -> Array:
	var out: Array = []
	for a in actions:
		out.append(a)
		if a.has("then"):
			out += _flatten(a["then"])
	return out


func _open() -> void:
	shot = get_viewport().get_texture().get_image()   # the screen as it is, before the panel shows
	comment.text = ""
	info.text = "Night %d · %s · the screenshot is taken. What's wrong?" % [GameState.stage, GameState.room]
	panel.visible = true
	get_tree().paused = true
	comment.grab_focus()


func _close() -> void:
	panel.visible = false
	get_tree().paused = false


func _save() -> void:
	var dir := _reports_dir().path_join("report_" + Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_"))
	DirAccess.make_dir_recursive_absolute(dir)
	if shot:
		shot.save_png(dir.path_join("screenshot.png"))
	var f := FileAccess.open(dir.path_join("report.txt"), FileAccess.WRITE)
	if f:
		f.store_string(_report_text())
		f.close()
	_close()
	var main := get_tree().current_scene
	if main and main.has_method("say"):
		main.say("Report saved. Thank you! (playtest_reports folder next to the game)")


func _report_text() -> String:
	var t := PackedStringArray()
	t.append("COMMENT")
	t.append(comment.text.strip_edges() if comment.text.strip_edges() != "" else "(none)")
	t.append("")
	t.append("WHERE")
	t.append("Game version: %s" % ProjectSettings.get_setting("application/config/version", "?"))
	t.append("Date: %s   Play time this session: %s" % [Time.get_datetime_string_from_system(), _clock()])
	t.append("Night: %d   Room: %s" % [GameState.stage, GameState.room])
	t.append("Selected item: %s" % GameState.selected_item)
	t.append("Inventory: %s" % ", ".join(GameState.inventory))
	var main := get_tree().current_scene
	if main and main.has_method("_hint"):
		t.append("Current hint: %s" % main._hint())
	if main and "msg" in main and main.msg is Label:
		t.append("On screen: %s" % main.msg.text)
	t.append("")
	t.append("FLAGS (done so far)")
	var keys := GameState.flags.keys()
	keys.sort()
	for k in keys:
		t.append("  %s = %s" % [k, GameState.flags[k]])
	t.append("Unlocked rooms: %s" % ", ".join(GameState.unlocked.keys()))
	t.append("")
	t.append("LAST ROOMS")
	t.append_array(rooms_seen)
	t.append("")
	t.append("LAST MESSAGES")
	t.append_array(messages)
	t.append("")
	t.append("SYSTEM")
	t.append("%s · %s · window %s · screen %s · %d fps" % [OS.get_name(), OS.get_version(),
		DisplayServer.window_get_size(), DisplayServer.screen_get_size(), Engine.get_frames_per_second()])
	t.append("GPU: %s" % RenderingServer.get_video_adapter_name())
	t.append("")
	t.append("SAVE FILE (user://save.json)")
	if FileAccess.file_exists(GameState.SAVE_PATH):
		t.append(FileAccess.get_file_as_string(GameState.SAVE_PATH))
	return "\n".join(t)


## Next to the exe in the exported game; the project folder when run from Godot.
func _reports_dir() -> String:
	if OS.has_feature("template"):
		return OS.get_executable_path().get_base_dir().path_join("playtest_reports")
	return ProjectSettings.globalize_path("res://").path_join("playtest_reports")


func _clock() -> String:
	var s := (Time.get_ticks_msec() - started) / 1000
	return "%02d:%02d" % [s / 60, s % 60]


func _build_panel() -> void:
	var tag := Label.new()
	tag.text = "B: bug report   N: skip mission   M: skip night"
	tag.modulate = Color(1, 1, 1, 0.35)
	tag.position = Vector2(860, 692)
	add_child(tag)
	panel = PanelContainer.new()
	panel.visible = false
	panel.position = Vector2(340, 170)
	panel.size = Vector2(600, 380)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	panel.add_child(box)
	var head := Label.new()
	head.text = "Bug report (playtest)"
	head.add_theme_font_size_override("font_size", 24)
	box.add_child(head)
	info = Label.new()
	info.autowrap_mode = TextServer.AUTOWRAP_WORD
	box.add_child(info)
	comment = TextEdit.new()
	comment.placeholder_text = "What happened? What did you expect? (any language)"
	comment.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	comment.custom_minimum_size = Vector2(560, 200)
	box.add_child(comment)
	var row := HBoxContainer.new()
	box.add_child(row)
	var save := Button.new()
	save.text = "Save report"
	save.pressed.connect(_save)
	row.add_child(save)
	var cancel := Button.new()
	cancel.text = "Cancel (Esc)"
	cancel.pressed.connect(_close)
	row.add_child(cancel)
	add_child(panel)
