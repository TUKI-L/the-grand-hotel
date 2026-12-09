extends Node
## All sound is made here, no audio files: an old record (crackle, hiss, pops)
## playing a slow music-box waltz. Every night the record is more worn:
## more crackle, slower, more out of tune, skips. Night 5: the music comes from
## one room (Rooms.SOUND_TARGET), louder the closer you are. Night 6: almost nothing.
## Drop real public-domain records in audio/music/ later and play them instead.

const RATE := 22050.0
# An original little waltz (our own tune): [semitones from A4, beats]. -99 = rest.
const TUNE := [[3, 1], [7, 1], [10, 1], [12, 2], [10, 1], [8, 2], [7, 1], [5, 3],
	[3, 1], [5, 1], [7, 1], [8, 2], [7, 1], [5, 2], [3, 1], [2, 3],
	[0, 1], [3, 1], [7, 1], [10, 2], [12, 1], [15, 2], [14, 1], [12, 3],
	[10, 1], [8, 1], [7, 1], [5, 2], [2, 1], [3, 3], [-99, 3]]

var player: AudioStreamPlayer
var playback: AudioStreamGeneratorPlayback
var t := 0.0            # seconds into the tune
var note_i := 0
var note_t := 0.0       # seconds into the current note
var phase := 0.0
var phase2 := 0.0
var hiss := 0.0
var music_vol := 1.0    # target volume of the tune (night 5: distance to the sound)
var vol := 1.0


func _ready() -> void:
	player = AudioStreamPlayer.new()
	var gen := AudioStreamGenerator.new()
	gen.mix_rate = RATE
	gen.buffer_length = 0.25
	player.stream = gen
	player.volume_db = -8.0
	add_child(player)
	player.play()
	playback = player.get_stream_playback()


# ---------- one-shot sound effects (made in code too) ----------
var sfx_player: AudioStreamPlayer
var sfx_cache := {}


func sfx(name: String) -> void:
	if sfx_player == null:
		sfx_player = AudioStreamPlayer.new()
		sfx_player.volume_db = -6.0
		add_child(sfx_player)
	if not sfx_cache.has(name):
		sfx_cache[name] = _make_sfx(name)
	sfx_player.stream = sfx_cache[name]
	sfx_player.play()


## Build a short sound as 16-bit PCM.
func _make_sfx(name: String) -> AudioStreamWAV:
	var rate := 22050
	var notes: Array = []   # [start s, freq Hz, length s, volume, kind]
	match name:
		"click": notes = [[0.0, 1800.0, 0.03, 0.25, "tick"]]
		"door": notes = [[0.0, 70.0, 0.35, 0.8, "thud"], [0.05, 320.0, 0.4, 0.12, "creak"]]
		"pickup": notes = [[0.0, 880.0, 0.5, 0.35, "box"], [0.12, 1318.5, 0.6, 0.3, "box"]]
		"success": notes = [[0.0, 523.3, 0.9, 0.3, "box"], [0.14, 659.3, 0.9, 0.3, "box"], [0.28, 784.0, 0.9, 0.3, "box"], [0.42, 1046.5, 1.2, 0.3, "box"]]
		"fail": notes = [[0.0, 110.0, 0.4, 0.5, "thud"], [0.0, 116.0, 0.4, 0.3, "thud"]]
		"locked": notes = [[0.0, 900.0, 0.05, 0.3, "tick"], [0.09, 700.0, 0.05, 0.3, "tick"]]
	var length := 0.0
	for n in notes:
		length = maxf(length, n[0] + n[2])
	var count := int(length * rate) + 1
	var buf := PackedFloat32Array()
	buf.resize(count)
	for n in notes:
		var start := int(n[0] * rate)
		var len := int(n[2] * rate)
		for i in len:
			var t := float(i) / rate
			var env := exp(-t * (40.0 if n[4] == "tick" else (12.0 if n[4] == "thud" else (6.0 if n[4] == "creak" else 4.0))))
			var v := 0.0
			match n[4]:
				"tick": v = randf_range(-1, 1)
				"thud": v = sin(TAU * n[1] * t) + randf_range(-0.3, 0.3)
				"creak": v = sin(TAU * (n[1] + sin(t * 30.0) * 40.0) * t) * minf(t * 8.0, 1.0)
				"box": v = sin(TAU * n[1] * t) + 0.3 * sin(TAU * n[1] * 2.0 * t)
			if start + i < count:
				buf[start + i] += v * env * n[3]
	var data := PackedByteArray()
	data.resize(count * 2)
	for i in count:
		data.encode_s16(i * 2, int(clampf(buf[i], -1.0, 1.0) * 32000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = rate
	w.data = data
	return w


func _wear() -> float:
	return clampf((GameState.stage - 1) / 5.0, 0.0, 1.0)


func _process(_delta: float) -> void:
	if playback == null:
		return
	music_vol = _target_volume()
	var wear := _wear()
	var beat := 0.42 + wear * 0.25            # slower each night
	var detune := wear * 0.35                  # semitones of warble
	var crackle := 0.002 + wear * 0.02         # chance of a pop per sample
	var frames := playback.get_frames_available()
	for i in frames:
		vol = lerpf(vol, music_vol, 0.0005)
		var n: Array = TUNE[note_i]
		var dur: float = n[1] * beat
		var s := 0.0
		if n[0] > -99:
			var warble := sin(t * 1.3) * detune + sin(t * 0.21) * detune * 0.5
			var f := 440.0 * pow(2.0, (n[0] - 12 + warble) / 12.0)
			phase = fmod(phase + f / RATE, 1.0)
			phase2 = fmod(phase2 + f * 2.0 / RATE, 1.0)
			var env := exp(-note_t * 3.2)      # music-box pluck
			s = (sin(phase * TAU) + 0.3 * sin(phase2 * TAU)) * env * 0.22 * vol
		note_t += 1.0 / RATE
		t += 1.0 / RATE
		if note_t >= dur:
			note_t = 0.0
			note_i = (note_i + 1) % TUNE.size()
			# a worn record skips back a note now and then
			if randf() < wear * 0.12 and note_i > 1:
				note_i -= 2
		hiss = lerpf(hiss, randf_range(-1.0, 1.0), 0.3)
		s += hiss * (0.012 + wear * 0.02)
		if randf() < crackle:
			s += randf_range(-0.5, 0.5)
		playback.push_frame(Vector2(s, s))


## How loud the tune is where you are.
func _target_volume() -> float:
	var stage: int = GameState.stage
	if stage >= 6:
		return 0.12
	if stage == 5:
		var target: String = Rooms.SOUND_TARGET.get(_next_sound(), "")
		if target == "":
			return 0.15
		var d := _distance(GameState.room, target)
		return 1.0 / (1.0 + d * 1.4)
	return 1.0


func _next_sound() -> String:
	for goal in Rooms.STAGE_GOALS.get(5, []):
		if not GameState.flag(goal):
			return goal
	return ""


## Steps between two rooms through doors (and the lift).
func _distance(a: String, b: String) -> int:
	var seen := {a: 0}
	var queue := [a]
	while not queue.is_empty():
		var r: String = queue.pop_front()
		if r == b:
			return seen[r]
		for n in _neighbours(r):
			if not seen.has(n):
				seen[n] = seen[r] + 1
				queue.append(n)
	return 6


func _neighbours(id: String) -> Array:
	var r := Rooms.get_room(id)
	var out: Array = []
	for d in r.get("doors", []):
		out.append(d if d is String else d["to"])
	if r.has("back"):
		out.append(r["back"])
	for other in Rooms.DATA.keys():   # rooms whose back/doors lead here
		var o := Rooms.get_room(other)
		if o.get("back", "") == id:
			out.append(other)
	if id == "lift":
		out += ["basement_hall", "lobby", "corridor_1", "corridor_2"]
	return out
