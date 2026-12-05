extends Node
## Everything the game remembers: stage (night), current room, inventory,
## flags and which rooms have been unlocked. Saved to user://save.json.

signal changed

const SAVE_PATH := "user://save.json"
const MAX_STAGE := 6

var stage: int = 1
var room: String = "your_room"
var inventory: Array[String] = []
var flags: Dictionary = {}
var unlocked: Dictionary = {}
var selected_item: String = ""


func _ready() -> void:
	load_game()


func new_game() -> void:
	stage = 1
	room = "your_room"
	inventory.clear()
	flags.clear()
	unlocked.clear()
	selected_item = ""
	save_game()
	changed.emit()


# ---------- items and flags ----------

func has_item(id: String) -> bool:
	return inventory.has(id)


func give(id: String) -> void:
	if not inventory.has(id):
		inventory.append(id)


func take(id: String) -> void:
	inventory.erase(id)
	if selected_item == id:
		selected_item = ""


func set_flag(id: String, value: bool = true) -> void:
	flags[id] = value


func flag(id: String) -> bool:
	return flags.get(id, false)


# ---------- rooms: unlocking, then locking again ----------

## "open", "locked" (never opened yet) or "forgotten" (locked again by the fading memory)
func room_state(id: String) -> String:
	var r: Dictionary = Rooms.get_room(id)
	var lock_stage: int = r.get("lock_stage", 0)
	if lock_stage > 0 and stage >= lock_stage:
		return "forgotten"
	if r.get("open", false) or unlocked.get(id, false):
		return "open"
	return "locked"


func unlock(id: String) -> void:
	unlocked[id] = true


# ---------- stages ----------

func next_stage() -> void:
	stage = mini(stage + 1, MAX_STAGE)


# ---------- saving ----------

func save_game() -> void:
	var data := {
		"stage": stage,
		"room": room,
		"inventory": inventory,
		"flags": flags,
		"unlocked": unlocked,
	}
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(data))


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY:
		return
	stage = int(data.get("stage", 1))
	room = str(data.get("room", "your_room"))
	if Rooms.get_room(room).is_empty():
		room = "your_room"
	inventory.assign(data.get("inventory", []))
	flags = data.get("flags", {})
	unlocked = data.get("unlocked", {})
