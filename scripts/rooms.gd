class_name Rooms
extends RefCounted
## All rooms, items and their clickable spots live here as data.
##
## Room fields:
##   name, floor, color      what the grey box shows until real art exists
##   open                    true = open from the start
##   key                     item that unlocks it (used automatically if you carry it)
##   lock_stage              from this stage on the room is "forgotten" and locked again (0 = never)
##   doors                   rooms you can walk to: "room_id" or {"to": id, "label": text}
##   back                    room the bottom arrow leads to
##   spots                   clickable things, see main.gd run_spot() for the fields
##   (spot) sprite           character drawn in the spot rect: art/characters/<id>.svg
##   (spot) face             optional: sad / scared / laughing (default neutral)
##   art_flags               flags that swap the art: <room_id>__<flag>.svg is used once the flag is set
##
## Art: drop res://art/rooms/<room_id>.svg (or <room_id>_s<stage>.svg for a
## stage-specific version) and it replaces the grey box automatically.

const FLOORS := {
	"basement": "Basement",
	"ground": "Ground floor",
	"first": "1st floor",
	"second": "2nd floor",
	"top": "Top floor",
}

const ITEMS := {
	"glasses": {"name": "Reading glasses", "desc": "Round, gold-rimmed. Everything is sharper with them on."},
	"key_pool_room": {"name": "Small brass key", "desc": "The tag says 'Pool'. There is a pool?"},
	"cufflink": {"name": "Silver cufflink", "desc": "Engraved with a tiny '7'. Mr Badger wears these."},
	"pocket_watch": {"name": "Pocket watch", "desc": "Engraved: 'To my dearest, 1931.' The same year as yours. Is it yours?"},
	"record_piece_1": {"name": "Record piece (edge)", "desc": "A shard of black shellac."},
	"record_piece_2": {"name": "Record piece (label)", "desc": "Half a paper label: '...ways Yours'."},
	"record_piece_3": {"name": "Record piece (middle)", "desc": "The grooves still shine."},
	"white_feather": {"name": "White feather", "desc": "Soft and very white. A swan's. You hold it a little too long."},
}

## What must be done before you can sleep and move on to the next night.
const STAGE_GOALS := {
	1: ["memory_table", "got_feather"],
	2: ["got_watch", "memory_record"],
}

const DATA := {
	# ---------- 2nd floor ----------
	"your_room": {
		"name": "Your room", "floor": "second", "color": "#6b4a3a", "open": true,
		"back": "corridor_2",
		"spots": [
			{"label": "Photo on the wall", "rect": [291, 216, 123, 86],
				"do": [{"do": "say", "text": "You and the swan, laughing on a pier. On the back, in her hand: 'Our first summer, 1931.'"}]},
			{"label": "Locked drawer", "rect": [522, 403, 220, 61], "hide_flag": "got_glasses",
				"do": [{"do": "code", "code": "1931", "fail": "The little lock doesn't move.",
					"then": [{"do": "give", "item": "glasses"}, {"do": "flag", "flag": "got_glasses"},
						{"do": "say", "text": "Click. Your glasses, right where you left them. When did you leave them?"}]}]},
			{"label": "Bed", "rect": [816, 359, 372, 240],
				"do": [{"do": "sleep"}]},
		],
	},
	"corridor_2": {
		"name": "2nd floor corridor", "floor": "second", "color": "#5a4a3c", "open": true,
		"doors": ["your_room", "room_21", "room_23", "linen_closet", "sun_terrace", "lift",
			{"to": "corridor_1", "label": "Stairs down"}, {"to": "top_landing", "label": "Stairs up"}],
		"spots": [
			{"label": "Code lock on Room 23", "rect": [500, 420, 280, 110], "stages": [2, 2], "hide_flag": "room23_open",
				"do": [{"do": "code", "code": "742", "fail": "Three little dials. They click back to zero.",
					"then": [{"do": "unlock", "room": "room_23"}, {"do": "flag", "flag": "room23_open"},
						{"do": "say", "text": "The lock gives. The door to Room 23 creaks open by itself."}]}]},
		],
	},
	"room_21": {"name": "Room 21", "floor": "second", "color": "#5e4636", "key": "key_room_21", "back": "corridor_2"},
	"room_23": {
		"name": "Room 23", "floor": "second", "color": "#4f3e33", "key": "key_room_23", "back": "corridor_2",
		"spots": [
			{"label": "The rug", "rect": [80, 440, 260, 110], "stages": [2, 6],
				"do": [{"do": "say", "text": "A small dark stain, half hidden under the bed. Someone tried to scrub it out."}]},
			{"label": "Nightstand", "rect": [900, 420, 280, 110], "hide_flag": "got_watch",
				"do": [{"do": "give", "item": "pocket_watch"}, {"do": "flag", "flag": "got_watch"},
					{"do": "say", "text": "A pocket watch, still ticking. 'To my dearest, 1931.' You put it in your pocket. It feels like it was always yours."}]},
			{"label": "Under the pillow", "rect": [900, 300, 280, 100], "stages": [2, 2], "hide_flag": "got_piece_2",
				"do": [{"do": "give", "item": "record_piece_2"}, {"do": "flag", "flag": "got_piece_2"},
					{"do": "say", "text": "A piece of a broken record. Why would he keep this?"}]},
		],
	},
	"linen_closet": {"name": "Linen closet", "floor": "second", "color": "#8a8174", "key": "key_linen", "lock_stage": 5, "back": "corridor_2"},
	"sun_terrace": {"name": "Sun terrace", "floor": "second", "color": "#c2a46e", "key": "key_terrace", "lock_stage": 4, "back": "corridor_2"},

	# ---------- top ----------
	"top_landing": {
		"name": "Top landing", "floor": "top", "color": "#4a4038", "key": "key_top",
		"doors": ["clock_attic", "observatory", {"to": "corridor_2", "label": "Stairs down"}],
	},
	"clock_attic": {"name": "Clock tower attic", "floor": "top", "color": "#5c4a32", "key": "key_attic", "lock_stage": 6, "back": "top_landing"},
	"observatory": {"name": "Rooftop observatory", "floor": "top", "color": "#2f3a52", "key": "key_observatory", "lock_stage": 5, "back": "top_landing"},

	# ---------- 1st floor ----------
	"corridor_1": {
		"name": "1st floor corridor", "floor": "first", "color": "#5c4b3e", "open": true,
		"doors": ["games_room", "kids_playroom", "barber_shop", "writing_room", "chapel", "guest_wing", "lift",
			{"to": "grand_staircase", "label": "Stairs down"}, {"to": "corridor_2", "label": "Stairs up"}],
		"spots": [
			{"label": "Something on the carpet", "rect": [500, 420, 280, 110], "stages": [2, 2], "hide_flag": "got_cufflink",
				"do": [{"do": "give", "item": "cufflink"}, {"do": "flag", "flag": "got_cufflink"},
					{"do": "say", "text": "A silver cufflink with a tiny '7'. Mr Badger's. He never loses anything."}]},
		],
	},
	"guest_wing": {
		"name": "Guest wing", "floor": "first", "color": "#3c4a6a", "open": true, "back": "corridor_1",
		"doors": ["room_9", "room_12", "room_14", "room_16"],
	},
	"room_9": {"name": "Room 9", "floor": "first", "color": "#6e4c34", "open": true, "back": "guest_wing"},
	"room_12": {"name": "Room 12", "floor": "first", "color": "#8a9580", "open": true, "back": "guest_wing"},
	"room_14": {"name": "Room 14", "floor": "first", "color": "#b9908a", "open": true, "back": "guest_wing"},
	"room_16": {"name": "Room 16", "floor": "first", "color": "#6b6259", "open": true, "back": "guest_wing"},
	"games_room": {"name": "Games room", "floor": "first", "color": "#2f5a43", "key": "key_games", "lock_stage": 4, "back": "corridor_1"},
	"kids_playroom": {"name": "Kids' playroom", "floor": "first", "color": "#a3725e", "key": "key_playroom", "lock_stage": 3, "back": "corridor_1"},
	"barber_shop": {"name": "Barber shop", "floor": "first", "color": "#7d6a5a", "key": "key_barber", "lock_stage": 3, "back": "corridor_1"},
	"writing_room": {"name": "Writing and post room", "floor": "first", "color": "#5a4a36", "key": "key_writing", "lock_stage": 4, "back": "corridor_1"},
	"chapel": {"name": "Small chapel", "floor": "first", "color": "#4d4a5e", "key": "key_chapel", "lock_stage": 4, "back": "corridor_1"},

	# ---------- ground floor ----------
	"grand_staircase": {
		"name": "Grand staircase", "floor": "ground", "color": "#6e4b32", "open": true,
		"doors": [{"to": "corridor_1", "label": "Up to the 1st floor"}], "back": "lobby",
	},
	"lobby": {
		"name": "Lobby", "floor": "ground", "color": "#7a4a2e", "open": true,
		"doors": ["dining_room", "lounge", "library", "music_room", "conservatory", "grand_staircase", "lift"],
		"spots": [
			{"label": "Pile of luggage", "rect": [80, 440, 260, 130],
				"needs": "glasses", "fail": "Suitcases with little paper tags. Without your glasses the writing is a blur.",
				"do": [{"do": "say", "text": "Tags: 'Mrs Heron, room 12'. 'Mr Badger, room 23'. 'Miss Hare, room 21'. 'Old Owl, room 9'."}]},
			{"label": "Key board", "rect": [500, 440, 280, 130], "hide_flag": "got_pool_key",
				"needs": "glasses", "fail": "Rows of hooks and keys. Without your glasses the names are just a blur.",
				"do": [{"do": "sequence",
					"prompt": "Four keys fell off the board. Hang them back. The hooks read, left to right: Heron, Badger, Hare, Owl.",
					"options": ["9", "12", "21", "23"], "answer": ["12", "23", "21", "9"],
					"fail": "That doesn't look right. The keys slip off again.",
					"then": [{"do": "give", "item": "key_pool_room"}, {"do": "flag", "flag": "got_pool_key"},
						{"do": "say", "text": "Every key back on its hook. One is left in your hand, its tag says 'Pool'. Nobody here remembers a pool."}]}]},
			{"label": "Note at reception", "rect": [940, 440, 240, 130], "stages": [2, 2],
				"needs": "glasses", "fail": "A folded note. Too small to read without glasses.",
				"do": [{"do": "say", "text": "'Room 23: new code. His cufflink, then the steps from the water, then his table.' The handwriting shakes."}]},
		],
	},
	"dining_room": {
		"name": "Dining room", "floor": "ground", "color": "#6a3b2c", "open": true, "doors": ["kitchen"], "back": "lobby",
		"spots": [
			{"label": "Menu card", "rect": [80, 440, 240, 110],
				"needs": "glasses", "fail": "Tiny curly handwriting. You'd need your glasses.",
				"do": [{"do": "say", "text": "Under tonight's menu, in her hand: 'Spoon first, then the bread plate, then my teacup. And a flower, always a flower.'"}]},
			{"label": "Your table", "rect": [380, 420, 300, 120], "hide_flag": "memory_table",
				"do": [{"do": "sequence",
					"prompt": "Set the table the way she liked it.",
					"options": ["Teacup", "Flower", "Soup spoon", "Fork", "Bread plate"],
					"answer": ["Soup spoon", "Bread plate", "Teacup", "Flower"],
					"fail": "No... that's not how she did it.",
					"then": [{"do": "flag", "flag": "memory_table"},
						{"do": "say", "text": "A memory: she laughs as you knock over the sugar. Sunlight on white feathers. 'You'll never learn,' she says. You never did."}]}]},
			{"label": "Your table, set for two", "rect": [380, 420, 300, 120], "show_flag": "memory_table",
				"do": [{"do": "say", "text": "Two places, neatly set. Hers is so tidy."}]},
			{"label": "Empty chair", "rect": [940, 440, 240, 110], "stages": [2, 6],
				"do": [{"do": "say", "text": "Mr Badger's chair is empty. His napkin is still folded. The little brass sign says 'Table 2'."}]},
			{"label": "Mr Badger's chair", "rect": [940, 440, 240, 110], "stages": [1, 1],
				"do": [{"do": "say", "text": "Mr Badger is already tucking a napkin under his chin. 'There you are!'"}]},
		],
	},
	"kitchen": {"name": "Kitchen", "floor": "ground", "color": "#8d8676", "key": "key_kitchen", "doors": ["dining_room"]},
	"lounge": {
		"name": "Lounge", "floor": "ground", "color": "#5e3a3a", "open": true, "lock_stage": 6,
		"doors": [{"to": "pool_room", "label": "A narrow door"}], "back": "lobby",
		"spots": [
			{"label": "Sofa cushions", "rect": [80, 440, 260, 110], "stages": [2, 2], "hide_flag": "got_piece_1",
				"do": [{"do": "give", "item": "record_piece_1"}, {"do": "flag", "flag": "got_piece_1"},
					{"do": "say", "text": "Between the cushions: a sharp black shard. Part of a record."}]},
		],
	},
	"library": {"name": "Library", "floor": "ground", "color": "#4a3a2a", "key": "key_library", "lock_stage": 6, "back": "lobby"},
	"music_room": {
		"name": "Music room", "floor": "ground", "color": "#5a3e4e", "open": true, "lock_stage": 6, "back": "lobby",
		"spots": [
			{"label": "Gramophone", "rect": [500, 420, 280, 110], "hide_flag": "memory_record",
				"needs": ["record_piece_1", "record_piece_2", "record_piece_3"],
				"fail": "The gramophone waits. You'd need a record. A whole one.",
				"do": [{"do": "take", "item": "record_piece_1"}, {"do": "take", "item": "record_piece_2"}, {"do": "take", "item": "record_piece_3"},
					{"do": "flag", "flag": "memory_record"},
					{"do": "say", "text": "You fit the pieces together. It crackles, skips, then plays: 'Always Yours'. Your song. You remember her humming it. You can't remember her face."}]},
			{"label": "Gramophone", "rect": [500, 420, 280, 110], "show_flag": "memory_record",
				"do": [{"do": "say", "text": "The record turns and turns. The song loops, a little more broken each time."}]},
		],
	},
	"conservatory": {"name": "Glass conservatory", "floor": "ground", "color": "#4e6a4a", "key": "key_conservatory", "lock_stage": 4, "back": "lobby"},

	# ---------- basement ----------
	"basement_hall": {
		"name": "Basement hall", "floor": "basement", "color": "#3e3a36", "open": true,
		"doors": ["pool_room", "boiler_room", "wine_cellar", "laundry", "lift"],
	},
	"pool_room": {
		"name": "Pool room", "floor": "basement", "color": "#2e5a66", "key": "key_pool_room", "lock_stage": 5, "art_flags": ["pool_drained"],
		"doors": [{"to": "basement_hall", "label": "Service door"}], "back": "lounge",
		"spots": [
			{"label": "Mosaic on the floor", "rect": [80, 440, 260, 110],
				"do": [{"do": "say", "text": "Little tiles in a curve: a shell, then a fish, then a wave, then a moon."}]},
			{"label": "Four valves", "rect": [880, 420, 300, 120], "hide_flag": "pool_drained",
				"do": [{"do": "sequence",
					"prompt": "Four rusty valves, each with a little brass picture.",
					"options": ["Moon", "Shell", "Wave", "Fish"], "answer": ["Shell", "Fish", "Wave", "Moon"],
					"fail": "The pipes groan, then go quiet.",
					"then": [{"do": "flag", "flag": "pool_drained"},
						{"do": "say", "text": "The water drains away with a long, sad gurgle."}]}]},
			{"label": "Wet footprints", "rect": [80, 300, 260, 100], "stages": [2, 2],
				"do": [{"do": "say", "text": "Wet paw prints lead from the empty pool to the service door. You count them: 4."}]},
			{"label": "Drain grate", "rect": [380, 420, 260, 110], "stages": [2, 2], "show_flag": "pool_drained", "hide_flag": "got_piece_3",
				"do": [{"do": "give", "item": "record_piece_3"}, {"do": "flag", "flag": "got_piece_3"},
					{"do": "say", "text": "Stuck in the grate: the middle of a broken record."}]},
			{"label": "Bottom of the pool", "rect": [880, 420, 300, 120], "show_flag": "pool_drained", "hide_flag": "got_feather",
				"do": [{"do": "give", "item": "white_feather"}, {"do": "flag", "flag": "got_feather"},
					{"do": "say", "text": "On the wet tiles, one white feather. Dry, somehow."}]},
		],
	},
	"boiler_room": {"name": "Boiler room", "floor": "basement", "color": "#4a3328", "key": "key_boiler", "lock_stage": 5, "back": "basement_hall"},
	"wine_cellar": {"name": "Wine cellar", "floor": "basement", "color": "#3d2630", "key": "key_cellar", "lock_stage": 3, "back": "basement_hall"},
	"laundry": {"name": "Laundry", "floor": "basement", "color": "#6f7478", "key": "key_laundry", "lock_stage": 5, "back": "basement_hall"},

	# ---------- the lift ----------
	"lift": {
		"name": "The old lift", "floor": "", "color": "#4b3b2b", "open": true,
		"spots": [
			{"label": "B", "rect": [430, 300, 90, 90], "do": [{"do": "go", "room": "basement_hall"}]},
			{"label": "G", "rect": [540, 300, 90, 90], "do": [{"do": "go", "room": "lobby"}]},
			{"label": "1", "rect": [650, 300, 90, 90], "do": [{"do": "go", "room": "corridor_1"}]},
			{"label": "2", "rect": [760, 300, 90, 90], "do": [{"do": "go", "room": "corridor_2"}]},
		],
	},
}


static func get_room(id: String) -> Dictionary:
	return DATA.get(id, {})


static func item_name(id: String) -> String:
	return ITEMS.get(id, {}).get("name", id)


static func item_desc(id: String) -> String:
	return ITEMS.get(id, {}).get("desc", "")
