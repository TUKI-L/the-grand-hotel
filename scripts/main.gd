extends Control
## Draws the current room from Rooms.DATA: background (art or grey box),
## doors, clickable spots, back arrow, inventory bar and messages.
##
## Debug keys (only in debug builds): F1 previous stage, F2 next stage,
## F3 unlock every room, F4 new game.

const W := 1280.0
const H := 720.0
const DOOR_TOP := 120.0
const DOOR_H := 280.0

var bg: ColorRect
var art: TextureRect
var title: Label
var subtitle: Label
var layer: Control
var msg: Label
var inv_bar: HBoxContainer
var stage_label: Label
var hint: Label
var curtain: ColorRect
var curtain_text: Label
var title_box: VBoxContainer
var has_art := false
var post: ColorRect
var sound: Node
var say_tween: Tween
var memory_img: TextureRect
var busy := false       # a flashback or the ending is playing
var idle_time := 0.0    # seconds since the last bit of progress (a new flag)
var idle_flags := -1    # how many flags were set when the clock last reset
const OUTLINE := preload("res://scripts/outline.gdshader")
var talk_count := {}    # guest line -> how many times clicked (cycles their lines)
var nudges := 0         # how many times the fox has "remembered" since then
var no_chaos := false   # tests: no random doors / lift floors
var art_path := ""      # the room svg in use (its _front.svg goes over the guests)
var front_index := 0    # layer child index just after the last sprite
const SHADOW_SQUASH := 0.3   # how flat the cast shadow lies on the floor
const SHADOW_SKEW := 0.9      # radians; leans the shadow away from the light
const SHADOW_ALPHA := 0.42
var code_panel: PanelContainer
var code_edit: LineEdit
var code_pending: Dictionary = {}
var seq_panel: PanelContainer
var seq_prompt: Label
var seq_options: HBoxContainer
var seq_progress: Label
var seq_pending: Dictionary = {}
var seq_picked: Array = []


func _ready() -> void:
	_build_ui()
	_build_curtain()
	sound = preload("res://scripts/sound.gd").new()
	add_child(sound)
	GameState.changed.connect(refresh)
	refresh()
	# Dev shortcut: godot -- --room=lobby [--night=2] [--flag=x] skips the title screen.
	var dev := false
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--room="):
			GameState.room = arg.substr(7)
			dev = true
		elif arg.begins_with("--night="):
			GameState.stage = int(arg.substr(8))
		elif arg.begins_with("--flag="):
			GameState.set_flag(arg.substr(7))
		elif arg == "--glow":   # dev: show every hover highlight at once (for screenshots)
			(func():
				await get_tree().process_frame
				for c in layer.get_children():
					if (c is Node2D and c.get_child_count() == 2) or (c is TextureRect and c.material is ShaderMaterial and (c.material as ShaderMaterial).shader == OUTLINE):
						c.visible = true).call_deferred()
		elif arg == "--memory":   # dev: show a flashback (for screenshots)
			_memory.call_deferred("A memory: rain on the chapel roof, the two of you soaked and laughing too loud. She squeezes your hand. 'Here,' she says.")
	if dev:
		curtain.visible = false
		refresh()
		return
	_show_title()


# ---------- title screen and night transitions ----------

func _build_curtain() -> void:
	curtain = ColorRect.new()
	curtain.color = Color(0.03, 0.025, 0.02, 1)
	curtain.size = Vector2(W, H)
	curtain.z_index = 50
	add_child(curtain)
	curtain_text = Label.new()
	curtain_text.size = Vector2(W, 120)
	curtain_text.position = Vector2(0, H / 2 - 120)
	curtain_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	curtain_text.add_theme_font_size_override("font_size", 44)
	curtain_text.modulate = Color(0.95, 0.88, 0.72)
	curtain.add_child(curtain_text)
	title_box = VBoxContainer.new()
	title_box.position = Vector2(W / 2 - 120, H / 2 + 10)
	title_box.size = Vector2(240, 120)
	title_box.add_theme_constant_override("separation", 12)
	curtain.add_child(title_box)


func _show_title() -> void:
	curtain.visible = true
	curtain.modulate.a = 1.0
	curtain_text.text = "The Grand Hotel"
	for c in title_box.get_children():
		c.queue_free()
	if FileAccess.file_exists(GameState.SAVE_PATH):
		_title_button("Continue  (Night %d)" % GameState.stage, func(): _start(false))
	_title_button("New game", func(): _start(true))
	_title_button("Quit", func(): get_tree().quit())
	var help := Label.new()
	help.text = "Click things to look at them. What you carry is used by itself.
H: hint    Esc: menu    F11: fullscreen

version " + str(ProjectSettings.get_setting("application/config/version", "?"))
	help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	help.custom_minimum_size = Vector2(240, 0)
	help.modulate = Color(0.95, 0.88, 0.72, 0.5)
	help.add_theme_font_size_override("font_size", 15)
	title_box.add_child(help)


func _title_button(text: String, cb: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(240, 44)
	b.pressed.connect(cb)
	title_box.add_child(b)


func _start(fresh: bool) -> void:
	for c in title_box.get_children():
		c.queue_free()
	if fresh:
		GameState.new_game()
	refresh()
	await _fade_from_black("Night %d  ·  %s" % [GameState.stage, Rooms.NIGHT_NAMES.get(GameState.stage, "")])
	if fresh or GameState.stage == 1:
		say("You wake up. The hotel is warm and full of music. Everything is a blur. Where did you leave your glasses?")


func _fade_to_black(text: String) -> void:
	curtain.visible = true
	curtain_text.text = text
	curtain.modulate.a = 0.0
	var t := create_tween()
	t.tween_property(curtain, "modulate:a", 1.0, 1.6)
	await t.finished


func _fade_from_black(text: String) -> void:
	curtain.visible = true
	curtain_text.text = text
	curtain.modulate.a = 1.0
	await get_tree().create_timer(1.8).timeout
	var t := create_tween()
	t.tween_property(curtain, "modulate:a", 0.0, 1.6)
	await t.finished
	curtain.visible = false


# ---------- UI building ----------

func _build_ui() -> void:
	bg = ColorRect.new()
	bg.size = Vector2(W, H)
	add_child(bg)

	art = TextureRect.new()
	art.size = Vector2(W, H)
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = load("res://scripts/fade.gdshader")
	art.material = mat
	add_child(art)

	title = Label.new()
	title.position = Vector2(40, 24)
	title.add_theme_font_size_override("font_size", 34)
	add_child(title)

	subtitle = Label.new()
	subtitle.position = Vector2(42, 70)
	subtitle.modulate = Color(1, 1, 1, 0.6)
	add_child(subtitle)

	stage_label = Label.new()
	stage_label.position = Vector2(W - 200, 24)
	stage_label.size = Vector2(160, 30)
	stage_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stage_label.modulate = Color(1, 1, 1, 0.6)
	add_child(stage_label)

	layer = Control.new()
	layer.size = Vector2(W, H)
	layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(layer)
	# Full-screen night effect over the room and guests (scripts/night.gdshader).
	post = ColorRect.new()
	post.size = Vector2(W, H)
	post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pm := ShaderMaterial.new()
	pm.shader = load("res://scripts/night.gdshader")
	post.material = pm
	add_child(post)
	hint = Label.new()
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	hint.add_theme_constant_override("outline_size", 6)
	hint.z_index = 10
	add_child(hint)

	msg = Label.new()
	msg.position = Vector2(40, 612)
	msg.size = Vector2(W - 80, 30)
	msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(msg)

	var bar_bg := ColorRect.new()
	bar_bg.color = Color(0, 0, 0, 0.45)
	bar_bg.position = Vector2(0, 650)
	bar_bg.size = Vector2(W, 70)
	add_child(bar_bg)

	inv_bar = HBoxContainer.new()
	inv_bar.position = Vector2(40, 660)
	inv_bar.size = Vector2(W - 80, 50)
	inv_bar.add_theme_constant_override("separation", 10)
	add_child(inv_bar)

	_build_code_panel()
	_build_sequence_panel()


func _build_code_panel() -> void:
	code_panel = PanelContainer.new()
	code_panel.position = Vector2(W / 2 - 160, H / 2 - 70)
	code_panel.size = Vector2(320, 140)
	code_panel.visible = false
	var box := VBoxContainer.new()
	code_panel.add_child(box)
	var lbl := Label.new()
	lbl.text = "Enter the code"
	box.add_child(lbl)
	code_edit = LineEdit.new()
	code_edit.max_length = 12
	code_edit.text_submitted.connect(func(_t): _submit_code())
	box.add_child(code_edit)
	var row := HBoxContainer.new()
	box.add_child(row)
	var ok := Button.new()
	ok.text = "Try"
	ok.pressed.connect(_submit_code)
	row.add_child(ok)
	var cancel := Button.new()
	cancel.text = "Step back"
	cancel.pressed.connect(func(): code_panel.visible = false)
	row.add_child(cancel)
	add_child(code_panel)


## A puzzle where you click options in the right order (keys, valves, table setting).
func _build_sequence_panel() -> void:
	seq_panel = PanelContainer.new()
	seq_panel.position = Vector2(W / 2 - 420, H / 2 - 130)
	seq_panel.size = Vector2(840, 260)
	seq_panel.visible = false
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	seq_panel.add_child(box)
	seq_prompt = Label.new()
	seq_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	seq_prompt.custom_minimum_size = Vector2(800, 0)
	box.add_child(seq_prompt)
	seq_options = HBoxContainer.new()
	seq_options.add_theme_constant_override("separation", 10)
	box.add_child(seq_options)
	seq_progress = Label.new()
	seq_progress.modulate = Color(1, 1, 1, 0.7)
	box.add_child(seq_progress)
	var row := HBoxContainer.new()
	box.add_child(row)
	var reset := Button.new()
	reset.text = "Start over"
	reset.pressed.connect(_reset_sequence)
	row.add_child(reset)
	var cancel := Button.new()
	cancel.text = "Step back"
	cancel.pressed.connect(func(): seq_panel.visible = false)
	row.add_child(cancel)
	add_child(seq_panel)


func _open_sequence(a: Dictionary) -> void:
	seq_pending = a
	seq_prompt.text = a.get("prompt", "")
	for c in seq_options.get_children():
		c.queue_free()
	for opt in a.get("options", []):
		var b := Button.new()
		b.text = str(opt)
		b.custom_minimum_size = Vector2(120, 48)
		b.pressed.connect(func(): _pick_sequence(str(opt)))
		seq_options.add_child(b)
	_reset_sequence()
	seq_panel.visible = true


func _reset_sequence() -> void:
	seq_picked.clear()
	seq_progress.text = "..."


func _pick_sequence(opt: String) -> void:
	sound.sfx("click")
	seq_picked.append(opt)
	seq_progress.text = " → ".join(PackedStringArray(seq_picked))
	var answer: Array = seq_pending.get("answer", [])
	if seq_picked.size() < answer.size():
		return
	seq_panel.visible = false
	var correct := true
	for i in answer.size():
		if str(answer[i]) != seq_picked[i]:
			correct = false
	if correct:
		sound.sfx("success")
		run_actions(seq_pending.get("then", []))
	else:
		sound.sfx("fail")
		say(seq_pending.get("fail", "Nothing happens."))


func _make_button(text: String, rect: Rect2, fill: Color) -> Button:
	var b := Button.new()
	b.text = text
	b.position = rect.position
	b.size = rect.size
	b.clip_text = true
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for state in ["normal", "hover", "pressed", "focus"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = fill if state == "normal" else fill.lightened(0.15)
		sb.border_color = Color(1, 0.9, 0.7, 0.35)
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(6)
		b.add_theme_stylebox_override(state, sb)
	layer.add_child(b)
	return b


## An invisible click area on top of the art: glows softly and shows its name on hover.
func _make_hotspot(text: String, rect: Rect2, dim := false, shape: Variant = null) -> Button:
	# shape: a polygon (Array of [x, y]) or a node (a guest's outline) shown on hover instead of the box
	var glow: CanvasItem = null
	if shape is Array and shape.size() >= 3:
		glow = _shape_glow(shape)
	elif shape is CanvasItem:
		glow = shape
	var b := Button.new()
	b.position = rect.position
	b.size = rect.size
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	for state in ["normal", "hover", "pressed", "focus"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0, 0, 0, 0.55) if dim else Color(0, 0, 0, 0)
		if (state == "hover" or state == "pressed") and glow == null:
			sb.bg_color = Color(0, 0, 0, 0.45) if dim else Color(1, 0.92, 0.75, 0.10)
			sb.border_color = Color(1, 0.9, 0.7, 0.45)
			sb.set_border_width_all(2)
		sb.set_corner_radius_all(8)
		b.add_theme_stylebox_override(state, sb)
	b.mouse_entered.connect(func():
		if glow:
			glow.visible = true
		hint.text = fade_text(text)
		var hw := hint.get_minimum_size().x
		hint.position = Vector2(clampf(rect.position.x + rect.size.x / 2 - hw / 2, 10, W - hw - 10), maxf(rect.position.y - 30, 100)))
	b.mouse_exited.connect(func():
		if glow:
			glow.visible = false
		hint.text = "")
	layer.add_child(b)
	return b


## The hover highlight in the shape of a thing: faint fill + soft outline.
func _shape_glow(poly: Array) -> Node2D:
	var pts := PackedVector2Array()
	for p in poly:
		pts.append(Vector2(p[0], p[1]))
	var n := Node2D.new()
	var fill := Polygon2D.new()
	fill.polygon = pts
	fill.color = Color(1, 0.92, 0.75, 0.08)
	n.add_child(fill)
	var line := Line2D.new()
	line.points = pts
	line.closed = true
	line.width = 2.0
	line.default_color = Color(1, 0.9, 0.7, 0.55)
	line.antialiased = true
	line.joint_mode = Line2D.LINE_JOINT_ROUND
	n.add_child(line)
	n.visible = false
	layer.add_child(n)
	return n


# ---------- drawing the room ----------

func refresh() -> void:
	var id: String = GameState.room
	var r: Dictionary = Rooms.get_room(id)

	# The colour slowly drains away as the stages go on.
	var base := Color.html(r.get("color", "#444444"))
	var fade := float(GameState.stage - 1) / 5.0
	bg.color = base.lerp(Color(0.22, 0.22, 0.22), fade * 0.6).darkened(fade * 0.35)
	art.texture = _room_art(id)
	has_art = art.texture != null
	# Art made for a specific night keeps its own colours; shared art drains with the nights.
	var own := ResourceLoader.exists("res://art/rooms/%s_s%d.svg" % [id, GameState.stage])
	(art.material as ShaderMaterial).set_shader_parameter("fade", 0.0 if own else fade)
	(post.material as ShaderMaterial).set_shader_parameter("night", GameState.stage)
	hint.text = ""

	title.text = fade_text(r.get("name", id))
	subtitle.text = Rooms.FLOORS.get(r.get("floor", ""), "")
	stage_label.text = "Night %d" % GameState.stage

	for c in layer.get_children():
		layer.remove_child(c)   # remove now, so child indexes below count only the new nodes
		c.queue_free()
	front_index = 0
	_draw_doors(r)
	_draw_spots(r)
	_draw_front_art()
	if r.has("back"):
		var back_id: String = r["back"]
		var b := _make_button("▼  " + Rooms.get_room(back_id).get("name", back_id), Rect2(W / 2 - 130, 566, 260, 40), Color(0, 0, 0, 0.45))
		b.pressed.connect(func(): go_to(back_id))
	_draw_inventory()


func _room_art(id: String) -> Texture2D:
	id = Rooms.get_room(id).get("art", id)   # a room can borrow another room's art
	var paths: Array = []
	# Puzzle progress can swap the art: "art_flags": ["pool_drained"] -> pool_room__pool_drained.svg
	var flags: Array = Rooms.get_room(id).get("art_flags", [])
	for i in range(flags.size() - 1, -1, -1):
		if GameState.flag(flags[i]):
			paths.append("res://art/rooms/%s__%s.svg" % [id, flags[i]])
	paths.append("res://art/rooms/%s_s%d.svg" % [id, GameState.stage])
	paths.append("res://art/rooms/%s.svg" % id)
	for path in paths:
		if ResourceLoader.exists(path):
			art_path = path
			return load(path)
	art_path = ""
	return null


## Furniture that stands in front of the guests (tables, chair backs) lives in <art>_front.svg,
## drawn after the sprites so guests sit IN chairs and BEHIND tables.
func _draw_front_art() -> void:
	var path := art_path.replace(".svg", "_front.svg")
	if art_path == "" or not ResourceLoader.exists(path):
		return
	var t := TextureRect.new()
	t.size = Vector2(W, H)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.texture = load(path)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.material = art.material
	layer.add_child(t)
	layer.move_child(t, front_index)


func _draw_doors(r: Dictionary) -> void:
	var doors: Array = []
	for d in r.get("doors", []):
		var to: String = d if d is String else d["to"]
		var rc := ArtRects.get_rect(GameState.room, to)
		if has_art and not rc.is_empty():
			var dd: Dictionary = {"to": to, "rect": rc}
			if d is Dictionary and d.has("label"):
				dd["label"] = d["label"]
			_draw_art_door(dd)
		else:
			doors.append(d)
	if doors.is_empty():
		return
	var gap := 16.0
	var w := minf(180.0, (W - 80.0 - gap * (doors.size() - 1)) / doors.size())
	var total := w * doors.size() + gap * (doors.size() - 1)
	var x := (W - total) / 2.0
	for d in doors:
		var to: String = d if d is String else d["to"]
		var label: String = Rooms.get_room(to).get("name", to) if d is String else d.get("label", to)
		var state := GameState.room_state(to)
		var fill := Color(0.12, 0.08, 0.06, 0.75)
		if state == "locked":
			label += "\n(locked)"
		elif state == "forgotten":
			label = "?"
			fill = Color(0.1, 0.1, 0.1, 0.5)
		var b := _make_button(label, Rect2(x, DOOR_TOP, w, DOOR_H), fill)
		b.pressed.connect(func(): try_door(to))
		x += w + gap


## A door drawn in the art: an invisible hotspot. Forgotten doors are darkened.
func _draw_art_door(d: Dictionary) -> void:
	var to: String = d["to"]
	var label: String = d.get("label", Rooms.get_room(to).get("name", to))
	var state := GameState.room_state(to)
	if state == "locked":
		label += " (locked)"
	elif state == "forgotten":
		label = "?"
	var rc: Array = d["rect"]
	var b := _make_hotspot(label, Rect2(rc[0], rc[1], rc[2], rc[3]), state == "forgotten", ArtRects.get_poly(GameState.room, to))
	b.pressed.connect(func(): try_door(to))


func _draw_spots(r: Dictionary) -> void:
	for s in Guests.for_room(GameState.room) + r.get("spots", []):   # room spots last = on top of guests for clicks
		if not _spot_visible(s):
			continue
		var rc: Array = s["rect"]
		var art_rc := ArtRects.get_rect(GameState.room, s.get("label", ""))
		if has_art and not art_rc.is_empty() and not s.has("sprite"):
			rc = art_rc
		var shape: Variant = ArtRects.get_poly(GameState.room, s.get("label", "")) if has_art else null
		if s.has("sprite"):
			# From night 4 the faces are gone: blank masks.
			shape = _draw_sprite(s["sprite"], rc, "blank" if GameState.stage >= 4 else s.get("face", ""), s.get("occ", ""))
		var rect := Rect2(rc[0], rc[1], rc[2], rc[3])
		if s.has("sprite"):   # click only the body, not the empty canvas around it
			rect = Rect2(rc[0] + rc[2] / 4, rc[1] + rc[3] / 20, rc[2] / 2, rc[3] * 9 / 10)
		var b: Button
		if has_art:
			b = _make_hotspot(s.get("label", "?"), rect, false, shape)
		else:
			b = _make_button(s.get("label", "?"), rect, Color(0.3, 0.22, 0.12, 0.6))
		b.pressed.connect(func(): run_spot(s))


## A character (or other cut-out) standing in the room: art/characters/<id>.svg,
## drawn into the spot's rect and drained of colour like the room.
## face: "" (neutral), "sad", "scared" or "laughing" -> <id>_<face>.svg if it exists.
func _draw_sprite(id: String, rc: Array, face: String = "", occ: String = "") -> CanvasItem:
	var path := "res://art/characters/%s.svg" % id
	if face != "" and ResourceLoader.exists("res://art/characters/%s_%s.svg" % [id, face]):
		path = "res://art/characters/%s_%s.svg" % [id, face]
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path)
	# Cast shadow: the same silhouette, squashed flat onto the floor and leaning back-right
	# (the room light comes from the front left). Pivot = the feet (canvas 100,405).
	var sh := Sprite2D.new()
	sh.texture = tex
	sh.centered = false
	sh.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height() * 405.0 / 420.0)
	sh.position = Vector2(rc[0] + rc[2] * 0.5, rc[1] + rc[3] * 405.0 / 420.0)
	sh.scale = Vector2(rc[2] / float(tex.get_width()), rc[3] / float(tex.get_height()) * SHADOW_SQUASH)
	sh.skew = SHADOW_SKEW
	sh.modulate = Color(0.08, 0.06, 0.05, SHADOW_ALPHA)
	layer.add_child(sh)
	# hover outline: drawn just behind the guest, so only the line around them shows
	var ol := TextureRect.new()
	ol.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ol.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ol.texture = tex
	ol.position = Vector2(rc[0], rc[1])
	ol.size = Vector2(rc[2], rc[3])
	ol.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var om := ShaderMaterial.new()
	om.shader = OUTLINE
	ol.material = om
	ol.visible = false
	layer.add_child(ol)
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE   # must come before size, or the texture's own size wins
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture = tex
	t.position = Vector2(rc[0], rc[1])
	t.size = Vector2(rc[2], rc[3])
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.material = art.material
	layer.add_child(t)
	# Furniture nearer than this guest (made by tools/guests.py), so they stand/sit BEHIND it.
	if occ != "" and ResourceLoader.exists(occ):
		var o := TextureRect.new()
		o.size = Vector2(W, H)
		o.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		o.texture = load(occ)
		o.mouse_filter = Control.MOUSE_FILTER_IGNORE
		o.material = art.material
		layer.add_child(o)
	front_index = layer.get_child_count()
	return ol


func _spot_visible(s: Dictionary) -> bool:
	var stages: Array = s.get("stages", [1, GameState.MAX_STAGE])
	if GameState.stage < stages[0] or GameState.stage > stages[1]:
		return false
	if s.has("hide_flag") and GameState.flag(s["hide_flag"]):
		return false
	if s.has("show_flag") and not GameState.flag(s["show_flag"]):
		return false
	return true


func _draw_inventory() -> void:
	for c in inv_bar.get_children():
		c.queue_free()
	if GameState.inventory.is_empty():
		var empty := Label.new()
		empty.text = "Your pockets are empty."
		empty.modulate = Color(1, 1, 1, 0.5)
		inv_bar.add_child(empty)
		return
	for item in GameState.inventory:
		var b := Button.new()
		b.text = Rooms.item_name(item)
		b.toggle_mode = true
		b.button_pressed = GameState.selected_item == item
		b.pressed.connect(func(): _select_item(item))
		inv_bar.add_child(b)


func _select_item(item: String) -> void:
	GameState.selected_item = "" if GameState.selected_item == item else item
	if GameState.selected_item != "":
		say(Rooms.item_desc(item))
	_draw_inventory()


# ---------- actions ----------

func _door_ids(r: Dictionary) -> Array:
	var out: Array = []
	for d in r.get("doors", []):
		out.append(d if d is String else d["to"])
	if r.has("back"):
		out.append(r["back"])
	return out


## Labels fade as the memory goes: night 3 loses letters, night 5 has none left.
func fade_text(t: String) -> String:
	var keep: float = [1.0, 1.0, 1.0, 0.6, 0.3, 0.0, 0.0][GameState.stage]
	if keep >= 1.0:
		return t
	var out := ""
	for i in t.length():
		var c := t[i]
		out += c if c == " " or float((i * 7919 + t.length() * 31) % 100) / 100.0 < keep else "_"
	return out


## A memory flashback: the room fades away, the memory is told, the room comes back.
func _memory(text: String) -> void:
	busy = true
	_memory_look(true)
	await _fade_to_black(text)
	await get_tree().create_timer(3.0 + text.length() * 0.045).timeout
	await _fade_from_black(text)
	_memory_look(false)
	busy = false


## Flashbacks: warm sepia instead of black, her faded figure, smaller wrapped text.
func _memory_look(on: bool) -> void:
	if memory_img == null:
		memory_img = TextureRect.new()
		memory_img.texture = load("res://art/characters/swan.svg")
		memory_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		memory_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		memory_img.position = Vector2(W - 330, 150)
		memory_img.size = Vector2(240, 504)
		memory_img.modulate = Color(1.1, 1.05, 0.95, 0.34)
		memory_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
		curtain.add_child(memory_img)
		curtain.move_child(memory_img, 0)
	memory_img.visible = on
	curtain.color = Color(0.2, 0.15, 0.1, 1) if on else Color(0.03, 0.025, 0.02, 1)
	curtain_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if on else TextServer.AUTOWRAP_OFF
	curtain_text.add_theme_font_size_override("font_size", 28 if on else 44)
	curtain_text.size = Vector2(820, 300) if on else Vector2(W, 120)
	curtain_text.position = Vector2(120, H / 2 - 150) if on else Vector2(0, H / 2 - 120)


func _ending() -> void:
	busy = true
	_memory_look(true)
	memory_img.modulate.a = 0.0
	await _fade_to_black("You sit down at your table. Two cups of tea.")
	await get_tree().create_timer(4.0).timeout
	curtain_text.text = "One of them stays untouched."
	create_tween().tween_property(memory_img, "modulate:a", 0.35, 3.0)
	await get_tree().create_timer(5.0).timeout
	var found := 0
	for i in range(1, Rooms.KEEPSAKES + 1):
		if GameState.flag("keepsake_%d" % i):
			found += 1
	if found == Rooms.KEEPSAKES:
		curtain_text.text = "You lay her things beside her cup: the hairpin, the glove, the lily, the handkerchief, the ticket.
For a moment, her tea is warm."
		create_tween().tween_property(memory_img, "modulate:a", 0.7, 3.0)
		await get_tree().create_timer(7.0).timeout
	elif found > 0:
		curtain_text.text = "You lay what you found of hers beside her cup."
		await get_tree().create_timer(4.0).timeout
	create_tween().tween_property(memory_img, "modulate:a", 0.0, 3.0)
	await get_tree().create_timer(3.0).timeout
	_memory_look(false)
	curtain_text.text = "The Grand Hotel"
	await get_tree().create_timer(4.0).timeout
	GameState.new_game()
	busy = false
	_show_title()


## Lost players get a quiet nudge: after a while without progress the fox half-remembers
## what he was doing (the same text as the H hint, but as a thought).
func _process(delta: float) -> void:
	if curtain.visible or busy or title_box.get_child_count() > 0:
		return
	if GameState.flags.size() != idle_flags:
		idle_flags = GameState.flags.size()
		idle_time = 0.0
		nudges = 0
		return
	idle_time += delta
	if _should_nudge():
		idle_time = 0.0
		nudges += 1
		say("You try to remember what you were doing... " + _hint().trim_prefix("(Hint) "))


## When the fox should think out loud. idle_time = seconds without progress since the
## last nudge (or since the last progress), nudges = how many he has had already.
func _should_nudge() -> bool:
	# Night 1-2: first after 90 s, then 2.5 and 3.5 min apart, then stop (H still works).
	# Night 3+: the fox is too lost to remind himself; finding the way is part of it.
	if GameState.stage >= 3 or nudges >= 3:
		return false
	return idle_time > 90.0 + nudges * 60.0


func _hint() -> String:
	var goals: Array = Rooms.STAGE_GOALS.get(GameState.stage, [])
	if GameState.stage == 6:
		goals = ["tea_made", "feather_laid"]
	var order: Array = []
	for h in Rooms.HINTS:
		order.append(h[0])
	for goal in goals:
		if GameState.flag(goal):
			continue
		# give the hint for the earliest unfinished step that leads to this goal
		var gi := order.find(goal)
		for i in range(maxi(gi, 0) + 1):
			var h: Array = Rooms.HINTS[i]
			if i == gi or (gi >= 0 and _same_night(h[0], goal) and not GameState.flag(h[0])):
				if not GameState.flag(h[0]):
					return "(Hint) " + h[1]
	if GameState.stage < 6:
		return "(Hint) You've done what you needed tonight. Go back to bed."
	return "(Hint) Your table in the dining room."


## Steps that belong to the same night as a goal (so hints don't jump back to old nights).
func _same_night(step: String, goal: String) -> bool:
	var nights := {"got_glasses": 1, "got_pool_key": 1, "memory_table": 1, "pool_drained": 1, "got_feather": 1,
		"watered": 1, "memory_garden": 1, "got_tinykey": 1, "memory_musicbox": 1,
		"room23_open": 2, "got_watch": 2, "memory_record": 2, "got_cellar_note": 2, "found_glove": 2, "found_route": 2,
		"got_words_1": 4, "got_words_2": 4, "got_words_3": 4, "memory_song": 4,
		"got_postcards": 3, "memory_trip": 3, "memory_terrace": 3,
		"got_sketch_1": 4, "got_sketch_2": 4, "got_sketch_3": 4, "memory_face": 4,
		"tea_made": 6, "feather_laid": 6}
	return nights.get(step, 0) == nights.get(goal, -1)


func say(text: String) -> void:
	msg.text = text
	# letters appear one by one, like someone remembering as they speak
	msg.visible_ratio = 0.0
	if say_tween:
		say_tween.kill()
	say_tween = create_tween()
	say_tween.tween_property(msg, "visible_ratio", 1.0, clampf(text.length() * 0.018, 0.2, 1.6))


func go_to(id: String) -> void:
	sound.sfx("door")
	code_panel.visible = false
	seq_panel.visible = false
	GameState.room = id
	GameState.save_game()
	# a quick dip to black between rooms
	if is_inside_tree() and post != null:
		var t := create_tween()
		modulate = Color(0.3, 0.3, 0.3)
		t.tween_property(self, "modulate", Color.WHITE, 0.25)
	refresh()


func try_door(id: String) -> void:
	# Night 3: some corridors loop back on themselves the first few times.
	var loops: Dictionary = Rooms.LOOPS.get(GameState.stage, {})
	if loops.has(id):
		var k := "loop_%d_%s" % [GameState.stage, id]
		var n: int = int(GameState.flags.get(k, 0))
		if n < int(loops[id]):
			GameState.flags[k] = n + 1
			say(Rooms.LOOP_TEXT[n % Rooms.LOOP_TEXT.size()])
			return
	# Night 4: doors don't always lead where they used to.
	if GameState.stage == 4 and not no_chaos and GameState.room_state(id) == "open" and randf() < 0.45:
		var opts: Array = []
		for d in _door_ids(Rooms.get_room(GameState.room)):
			if d != id and GameState.room_state(d) == "open":
				opts.append(d)
		if not opts.is_empty():
			go_to(opts.pick_random())
			say("This isn't where that door used to go.")
			return
	match GameState.room_state(id):
		"open":
			go_to(id)
		"forgotten":
			sound.sfx("locked")
			say("You stand at the door, but you can't remember what was behind it.")
		"locked":
			var key: String = Rooms.get_room(id).get("key", "")
			if key != "" and GameState.has_item(key):
				GameState.unlock(id)
				say("The %s fits. The door opens." % Rooms.item_name(key).to_lower())
				go_to(id)
			else:
				sound.sfx("locked")
				say("Locked.")


func run_spot(s: Dictionary) -> void:
	var need: Variant = s.get("needs", "")
	var needs: Array = need if need is Array else ([] if str(need) == "" else [need])
	for n in needs:
		if not GameState.has_item(str(n)):
			say(s.get("fail", "Nothing happens."))
			return
	# a guest you can show something to: {"show": {"item", "flag", "do"}}
	var show: Dictionary = s.get("show", {})
	if not show.is_empty() and GameState.has_item(show["item"]) and not GameState.flag(show["flag"]):
		run_actions(show["do"])
		return
	run_actions(s.get("do", []))


func run_actions(actions: Array) -> void:
	for a in actions:
		match a.get("do", ""):
			"say":
				say(a["text"])
			"cycle":   # turn something step by step: each click shows the next state; the answer state runs "then"
				var states: Array = a["states"]
				var n: int = (int(talk_count.get(a["id"], -1)) + 1) % states.size()
				talk_count[a["id"]] = n
				say(states[n])
				if n == int(a["answer"]):
					run_actions(a.get("then", []))
					return
			"talk":   # a guest with several lines: the next one each click (not saved)
				var lines: Array = a["lines"]
				var k: String = lines[0]
				var i: int = talk_count.get(k, 0)
				say(lines[i % lines.size()])
				talk_count[k] = i + 1
			"give":
				GameState.give(a["item"])
				sound.sfx("pickup")
			"take":
				GameState.take(a["item"])
			"flag":
				GameState.set_flag(a["flag"])
			"unlock":
				GameState.unlock(a["room"])
			"go":
				GameState.room = a["room"]
				# From night 3 the old lift sometimes stops at the wrong floor.
				if GameState.stage >= 3 and not no_chaos and not a.get("exact", false) and randf() < 0.3:
					GameState.room = ["basement_hall", "lobby", "corridor_1", "corridor_2"].pick_random()
					say("The lift shudders and stops. This isn't the floor you pressed.")
			"sleep":
				_sleep()
				return
			"memory":
				sound.sfx("success")
				GameState.save_game()
				refresh()
				_memory(a["text"])
				return
			"ending":
				_ending()
				return
			"keepsake":
				sound.sfx("pickup")
				var found := 0
				for i in range(1, Rooms.KEEPSAKES + 1):
					if GameState.flag("keepsake_%d" % i):
						found += 1
				say("%s  (Something of hers: %d of %d)" % [a["text"], found, Rooms.KEEPSAKES])
			"sequence":
				_open_sequence(a)
				return
			"code":
				code_pending = a
				code_edit.text = ""
				code_panel.visible = true
				code_edit.grab_focus()
				return
	GameState.save_game()
	refresh()


func _submit_code() -> void:
	code_panel.visible = false
	if code_edit.text.strip_edges() == str(code_pending.get("code", "")):
		sound.sfx("success")
		run_actions(code_pending.get("then", []))
	else:
		sound.sfx("fail")
		say(code_pending.get("fail", "Nothing happens."))


## A page of the fox's diary, written out letter by letter on the dark screen.
func _diary(text: String) -> void:
	if text == "" or no_chaos:
		return
	busy = true
	curtain_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	curtain_text.add_theme_font_size_override("font_size", 26)
	curtain_text.size = Vector2(760, 320)
	curtain_text.position = Vector2((W - 760) / 2.0, H / 2 - 160)
	curtain_text.modulate = Color(0.85, 0.8, 0.68)
	curtain_text.text = text
	curtain_text.visible_ratio = 0.0
	var t := create_tween()
	t.tween_property(curtain_text, "visible_ratio", 1.0, text.length() * 0.045)
	await t.finished
	await get_tree().create_timer(3.0).timeout
	var f := create_tween()
	f.tween_property(curtain_text, "modulate:a", 0.0, 1.2)
	await f.finished
	curtain_text.text = ""
	curtain_text.modulate = Color(0.95, 0.88, 0.72)
	_memory_look(false)   # restores the normal title-card text layout
	busy = false


func _sleep() -> void:
	if GameState.stage >= GameState.MAX_STAGE:
		say("You lie down, but sleep doesn't come anymore.")
		return
	for goal in Rooms.STAGE_GOALS.get(GameState.stage, []):
		if not GameState.flag(goal):
			say("You aren't tired yet. Something in the hotel still needs you.")
			return
	await _fade_to_black("")
	await _diary(Rooms.DIARY.get(GameState.stage, ""))
	GameState.next_stage()
	GameState.room = "your_room"
	GameState.save_game()
	refresh()
	say("")
	await _fade_from_black("Night %d" % GameState.stage)
	say(Rooms.WAKE_TEXT.get(GameState.stage, "You wake up. Something in the hotel has changed."))


# ---------- debug ----------

func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	# F11 / Alt+Enter: fullscreen on/off.
	if key and key.pressed and (key.keycode == KEY_F11 or (key.keycode == KEY_ENTER and key.alt_pressed)):
		var fs := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if fs else DisplayServer.WINDOW_MODE_FULLSCREEN)
		return
	# H: a hint for the first thing still to do tonight.
	if key and key.pressed and key.keycode == KEY_H and not curtain.visible:
		say(_hint())
		return
	# Esc: back to the title screen (it is also the pause menu; the game is saved all the time).
	if key and key.pressed and key.keycode == KEY_ESCAPE and not busy:
		if code_panel.visible or seq_panel.visible:
			code_panel.visible = false
			seq_panel.visible = false
		elif not curtain.visible:
			GameState.save_game()
			_show_title()
		return
	if not OS.is_debug_build() or key == null or not key.pressed:
		return
	match key.keycode:
		KEY_F1:
			GameState.stage = maxi(1, GameState.stage - 1)
		KEY_F2:
			GameState.next_stage()
		KEY_F3:
			for id in Rooms.DATA.keys():
				GameState.unlock(id)
		KEY_F4:
			GameState.new_game()
		_:
			return
	GameState.save_game()
	refresh()
	say("[debug] Night %d" % GameState.stage)
