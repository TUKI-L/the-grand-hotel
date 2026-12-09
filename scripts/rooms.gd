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
	"tea_tray": {"name": "Tea for two", "desc": "Two cups on a little tray. Milk first."},
	"key_attic": {"name": "Attic key", "desc": "It was on the chair, under her book."},
	"unsent_letter": {"name": "Unsent letter", "desc": "Your handwriting. The ink has run."},
	"key_writing": {"name": "Little post-room key", "desc": "It came under your door. No note on the envelope, only your room number."},
	"key_chapel": {"name": "Chapel key", "desc": "Small and old. It was folded into your letter."},
	"key_games": {"name": "Games room key", "desc": "From the chapel's offering box. Strange place to keep it."},
	"key_laundry": {"name": "Laundry key", "desc": "On the porter's ring."},
	"key_boiler": {"name": "Boiler room key", "desc": "On the porter's ring. Sooty."},
	"key_linen": {"name": "Linen closet key", "desc": "On the porter's ring. It smells of starch."},
	"photo_piece_1": {"name": "Scrap of photo (wing)", "desc": "A white wing."},
	"photo_piece_2": {"name": "Scrap of photo (sleeve)", "desc": "A grey sleeve. Your suit?"},
	"photo_piece_3": {"name": "Scrap of photo (pier)", "desc": "Planks of a pier, and the sea."},
	"key_top": {"name": "Brass stair key", "desc": "For the stairs to the top of the tower."},
	"key_observatory": {"name": "Observatory key", "desc": "Tiny stars engraved on the bow."},
	"key_library": {"name": "Library key", "desc": "It was tucked in the record sleeve."},
	"white_feather": {"name": "White feather", "desc": "Soft and very white. A swan's. You hold it a little too long."},
}

## What must be done before you can sleep and move on to the next night.
const STAGE_GOALS := {
	1: ["memory_table", "got_feather"],
	2: ["got_watch", "memory_record"],
	3: ["memory_letter", "memory_chapel"],
	4: ["memory_photo", "memory_stars"],
	5: ["memory_dance", "memory_chair"],
}

## H key: a gentle nudge toward the first unfinished goal of the night (or a step before it).
const HINTS := [
	["got_glasses", "Everything is a blur. The photo on your wall has a year on it. Your desk drawer has a little lock."],
	["got_pool_key", "The luggage in the lobby has name tags. The key board downstairs is missing four keys."],
	["memory_table", "Read the menu card in the dining room. Then set your table the way she liked."],
	["pool_drained", "There's a pool behind the narrow door in the lounge. The floor mosaic shows an order."],
	["got_feather", "Look into the empty pool."],
	["room23_open", "Mr Badger's room has a new code: his cufflink, the steps from the water, his table. Check the reception note, the 1st floor corridor, the pool and the dining room."],
	["got_watch", "Room 23 is open now. Look around it."],
	["memory_record", "A record is broken into three pieces: the lounge sofa, Room 23, the pool drain. Then the gramophone."],
	["memory_letter", "Something was slid under your door. The post room is on the 1st floor. If the corridor loops, keep walking."],
	["memory_chapel", "The chapel window shows the colours in order. Light the candles."],
	["memory_photo", "The porter's keys open the laundry, the boiler room and the linen closet. Three scraps of photo. Then the frame in your room: you, her, the pier."],
	["memory_stars", "The tower keys lead up the stairs from the 2nd floor. The star chart in the observatory names her stars."],
	["memory_dance", "Listen. The music is louder the closer you get. Start on the ground floor."],
	["memory_chair", "The music moved. A key came with the record. Follow it again."],
	["tea_made", "She'd want tea. The kitchen is behind the dining room."],
]

## Night 3: going into these rooms loops you back where you were, this many times.
const LOOPS := {3: {"writing_room": 2, "chapel": 1, "guest_wing": 1}}
const LOOP_TEXT := [
	"You walk down the corridor for a long time... and you're back where you started.",
	"The same carpet, the same lamp, the same door. Again.",
]
## Night 5: the music comes from this room until that memory is found (scripts/sound.gd).
const SOUND_TARGET := {"memory_dance": "music_room", "memory_chair": "library"}
## What you notice when you wake up each night.
const WAKE_TEXT := {
	2: "You wake up. The hotel is quieter tonight. Someone is missing.",
	3: "You wake up. The corridors feel longer than they should.",
	4: "You wake up. Nothing is where you left it. The guests have no faces.",
	5: "You wake up. Somewhere, a record is playing. You can't remember the words.",
	6: "You wake up. The hotel is empty. You know where you need to go.",
}

const DATA := {
	# ---------- 2nd floor ----------
	"your_room": {
		"name": "Your room", "floor": "second", "color": "#6b4a3a", "open": true,
		"back": "corridor_2",
		"spots": [
			{"label": "Envelope under the door", "rect": [40, 560, 200, 70], "stages": [3, 3], "hide_flag": "got_env",
				"do": [{"do": "give", "item": "key_writing"}, {"do": "flag", "flag": "got_env"},
					{"do": "say", "text": "An envelope, slid under your door. Inside, a small key and a card in your own handwriting: 'The post room. You never sent it.'"}]},
			{"label": "Porter's key ring", "rect": [40, 560, 200, 70], "stages": [4, 4], "hide_flag": "got_ring",
				"do": [{"do": "give", "item": "key_laundry"}, {"do": "give", "item": "key_boiler"}, {"do": "give", "item": "key_linen"},
					{"do": "flag", "flag": "got_ring"},
					{"do": "say", "text": "The porter's key ring, on the floor outside your door. He never lets go of it. Three keys: laundry, boiler, linen."}]},
			{"label": "Torn photo frame", "rect": [291, 216, 123, 86], "stages": [4, 6], "hide_flag": "memory_photo",
				"needs": ["photo_piece_1", "photo_piece_2", "photo_piece_3"],
				"fail": "The frame is empty. The photo has been torn out. The pieces must be somewhere in the hotel.",
				"do": [{"do": "sequence", "prompt": "Put it back the way it was: you, then her, then the pier behind you.",
					"options": ["The pier", "A white wing", "A grey sleeve"], "answer": ["A grey sleeve", "A white wing", "The pier"],
					"fail": "The pieces don't fit like that.",
					"then": [{"do": "take", "item": "photo_piece_1"}, {"do": "take", "item": "photo_piece_2"}, {"do": "take", "item": "photo_piece_3"},
						{"do": "give", "item": "key_top"}, {"do": "give", "item": "key_observatory"},
						{"do": "flag", "flag": "memory_photo"},
						{"do": "memory", "text": "The photo is whole again. You, her, the pier. But where her face should be, the paper is blank. Tucked behind it: two keys, for the tower."}]}]},
			{"label": "Photo on the wall", "rect": [291, 216, 123, 86], "stages": [1, 3],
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
	"room_21": {"name": "Room 21", "floor": "second", "color": "#5e4636", "open": true, "lock_stage": 6, "back": "corridor_2",
		"spots": [
			{"label": "Hatboxes", "rect": [420, 450, 120, 150],
				"do": [{"do": "say", "text": "Miss Hare's dancing shoes, worn right through at the toes."}]},
			{"label": "Mirror", "rect": [330, 200, 130, 140],
				"do": [{"do": "say", "text": "Lipstick on the glass: 'Don't forget to dance, darling.' You don't remember how."}]},
			{"label": "Bed", "rect": [660, 330, 320, 260],
				"do": [{"do": "say", "text": "Made up with hospital corners. Never slept in."}]},
			{"label": "Suitcase", "rect": [510, 540, 90, 105],
				"do": [{"do": "say", "text": "Packed, labelled, ready to leave. It has been ready for years."}]},
		],
	},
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
	"linen_closet": {"name": "Linen closet", "floor": "second", "color": "#8a8174", "key": "key_linen", "lock_stage": 5, "back": "corridor_2",
		"spots": [
			{"label": "Shelves of linen", "rect": [436, 150, 408, 300], "stages": [4, 4], "hide_flag": "got_pp3",
				"do": [{"do": "give", "item": "photo_piece_3"}, {"do": "flag", "flag": "got_pp3"},
					{"do": "say", "text": "Folded into a pillowcase: a scrap of photograph. Planks of a pier, and the sea."}]},
			{"label": "Laundry basket", "rect": [690, 450, 120, 150],
				"do": [{"do": "say", "text": "Sheets from Room 23. Nobody has changed them."}]},
		],
	},
	"sun_terrace": {"name": "Sun terrace", "floor": "second", "color": "#c2a46e", "open": true, "lock_stage": 4, "back": "corridor_2",
		"spots": [
			{"label": "White deckchair", "rect": [280, 440, 190, 160],
				"do": [{"do": "say", "text": "Her deckchair. Nobody sits in it. Nobody would dare."}]},
			{"label": "Green deckchair", "rect": [740, 440, 190, 140],
				"do": [{"do": "say", "text": "Your deckchair. The canvas is worn exactly to your shape."}]},
			{"label": "String of lights", "rect": [100, 140, 1080, 80],
				"do": [{"do": "say", "text": "Little bulbs strung across the terrace. Every night a few more go out."}]},
			{"label": "Little table", "rect": [460, 550, 160, 95],
				"do": [{"do": "say", "text": "Two glasses. One has lipstick on the rim, years old."}]},
		],
	},

	# ---------- top ----------
	"top_landing": {
		"name": "Top landing", "floor": "top", "color": "#4a4038", "key": "key_top", "lock_stage": 6,
		"doors": ["clock_attic", "observatory", {"to": "corridor_2", "label": "Stairs down"}],
	},
	"clock_attic": {"name": "Clock tower attic", "floor": "top", "color": "#5c4a32", "key": "key_attic", "lock_stage": 6, "back": "top_landing",
		"spots": [
			{"label": "The great clock", "rect": [490, 120, 300, 300], "hide_flag": "memory_clock",
				"do": [{"do": "flag", "flag": "memory_clock"},
					{"do": "memory", "text": "You wind the great clock. It ticks three times and stops at twenty past nine, like every clock in the hotel. Twenty past nine. That was the time. You had forgotten the time."}]},
			{"label": "The great clock", "rect": [490, 120, 300, 300], "show_flag": "memory_clock",
				"do": [{"do": "say", "text": "Twenty past nine. It will always be twenty past nine."}]},
			{"label": "Gears", "rect": [290, 260, 180, 180],
				"do": [{"do": "say", "text": "Brass teeth, locked together. Nothing turns."}]},
			{"label": "Old chest", "rect": [880, 460, 190, 140],
				"do": [{"do": "say", "text": "Her winter coats, folded in tissue paper. They still smell of her."}]},
		],
	},
	"observatory": {"name": "Rooftop observatory", "floor": "top", "color": "#2f3a52", "key": "key_observatory", "lock_stage": 5, "back": "top_landing",
		"spots": [
			{"label": "Star chart", "rect": [810, 230, 190, 140],
				"do": [{"do": "say", "text": "A chart of the Swan, Cygnus. Her stars, from the top: Deneb, Sadr, Gienah, Albireo. She circled it in pencil."}]},
			{"label": "Telescope", "rect": [400, 200, 140, 380], "hide_flag": "memory_stars",
				"do": [{"do": "sequence", "prompt": "Find the Swan again, one star at a time.",
					"options": ["Albireo", "Deneb", "Polaris", "Gienah", "Sadr"], "answer": ["Deneb", "Sadr", "Gienah", "Albireo"],
					"fail": "Just dark sky.",
					"then": [{"do": "flag", "flag": "memory_stars"},
						{"do": "memory", "text": "A memory: the two of you up here, naming stars. She points. 'That one's me, the swan. Look for me there, after.' You laughed at her. You shouldn't have laughed."}]}]},
			{"label": "Telescope", "rect": [400, 200, 140, 380], "show_flag": "memory_stars",
				"do": [{"do": "say", "text": "The Swan, right where she said."}]},
		],
	},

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
		"name": "Guest wing", "floor": "first", "color": "#3c4a6a", "open": true, "lock_stage": 6, "back": "corridor_1",
		"doors": ["room_9", "room_12", "room_14", "room_16"],
	},
	"room_9": {"name": "Room 9", "floor": "first", "color": "#6e4c34", "open": true, "back": "guest_wing"},
	"room_12": {"name": "Room 12", "floor": "first", "color": "#8a9580", "open": true, "back": "guest_wing"},
	"room_14": {"name": "Room 14", "floor": "first", "color": "#b9908a", "open": true, "back": "guest_wing"},
	"room_16": {"name": "Room 16", "floor": "first", "color": "#6b6259", "open": true, "back": "guest_wing"},
	"games_room": {"name": "Games room", "floor": "first", "color": "#2f5a43", "key": "key_games", "lock_stage": 4, "back": "corridor_1",
		"spots": [
			{"label": "Billiard table", "rect": [490, 420, 300, 160], "hide_flag": "decoy_game",
				"do": [{"do": "flag", "flag": "decoy_game"},
					{"do": "memory", "text": "A memory: you sink the black ball, she claps, you win. ...No. That isn't right. You never played billiards. That memory isn't yours."}]},
			{"label": "Billiard table", "rect": [490, 420, 300, 160], "show_flag": "decoy_game",
				"do": [{"do": "say", "text": "The balls haven't moved in years. Dust on the green cloth."}]},
			{"label": "Card table", "rect": [850, 464, 160, 146],
				"do": [{"do": "say", "text": "Two hands of cards, face down. One for you, one for someone who never came back to the table."}]},
			{"label": "Dartboard", "rect": [864, 200, 126, 120],
				"do": [{"do": "say", "text": "Three darts, all in the same hole. Someone had a very good night, long ago."}]},
		],
	},
	"kids_playroom": {"name": "Kids' playroom", "floor": "first", "color": "#a3725e", "open": true, "lock_stage": 3, "back": "corridor_1",
		"spots": [
			{"label": "Rocking horse", "rect": [390, 320, 100, 280],
				"do": [{"do": "say", "text": "It still rocks if you touch it. Back and forth. Back and forth."}]},
			{"label": "Dollhouse", "rect": [920, 340, 260, 290],
				"do": [{"do": "say", "text": "A tiny hotel. In its tiny dining room, two tiny chairs at one tiny table."}]},
			{"label": "Drawing on the table", "rect": [720, 430, 140, 80],
				"do": [{"do": "say", "text": "A child's drawing: a fox and a white bird under a huge yellow sun. Nobody signed it."}]},
			{"label": "Toy blocks", "rect": [220, 390, 130, 210],
				"do": [{"do": "say", "text": "Letter blocks. Someone stacked three: O, U, R."}]},
		],
	},
	"barber_shop": {"name": "Barber shop", "floor": "first", "color": "#7d6a5a", "open": true, "lock_stage": 3, "back": "corridor_1",
		"spots": [
			{"label": "Barber's chair", "rect": [520, 320, 120, 290],
				"do": [{"do": "say", "text": "They say you come for a trim every Thursday. You can't remember a single Thursday."}]},
			{"label": "Mirror", "rect": [700, 160, 270, 130],
				"do": [{"do": "say", "text": "An old fox looks back at you. Grey at the muzzle. When did that happen?"}]},
			{"label": "Razor on the stand", "rect": [700, 460, 90, 130], "stages": [2, 2],
				"do": [{"do": "say", "text": "A razor, wiped, but not well. A dark red smear on the strop. Mr Badger came in for a shave late last night."}]},
			{"label": "Tonic bottles", "rect": [260, 220, 270, 260],
				"do": [{"do": "say", "text": "Hair tonics in neat rows. One bottle is labelled with your name, in her handwriting."}]},
		],
	},
	"writing_room": {"name": "Writing and post room", "floor": "first", "color": "#5a4a36", "key": "key_writing", "lock_stage": 4, "back": "corridor_1",
		"spots": [
			{"label": "Pigeonholes", "rect": [244, 170, 280, 226], "hide_flag": "got_letter",
				"do": [{"do": "give", "item": "unsent_letter"}, {"do": "flag", "flag": "got_letter"},
					{"do": "say", "text": "A pigeonhole for every room. Only yours has something in it: a letter in your own handwriting. The ink has run."}]},
			{"label": "Writing desk", "rect": [516, 450, 200, 120], "hide_flag": "memory_letter",
				"needs": "unsent_letter", "fail": "Paper, a pen, an inkwell gone dry. You have nothing to write.",
				"do": [{"do": "sequence", "prompt": "The ink has run. Put the words of your letter back.",
					"options": ["at nine.", "Goodbye.", "Meet me", "in the chapel", "in the rain"], "answer": ["Meet me", "in the chapel", "at nine."],
					"fail": "No. You'd never have written that.",
					"then": [{"do": "take", "item": "unsent_letter"}, {"do": "give", "item": "key_chapel"}, {"do": "flag", "flag": "memory_letter"},
						{"do": "memory", "text": "A memory: you wrote this at this desk, ink on your cuffs, too nervous to post it. In the end you asked her in person. She said yes before you'd finished. A small key falls out of the envelope."}]}]},
			{"label": "Post box", "rect": [1040, 390, 130, 236],
				"do": [{"do": "say", "text": "The slot is taped shut. Nothing goes out of this hotel any more."}]},
		],
	},
	"chapel": {"name": "Small chapel", "floor": "first", "color": "#4d4a5e", "key": "key_chapel", "lock_stage": 4, "back": "corridor_1",
		"spots": [
			{"label": "Round window", "rect": [564, 176, 150, 144],
				"do": [{"do": "say", "text": "Coloured glass in a circle. From the top, going round: blue, rose, gold, white."}]},
			{"label": "Candles on the altar", "rect": [544, 390, 190, 130], "hide_flag": "memory_chapel",
				"do": [{"do": "sequence", "prompt": "Four candles in coloured glass holders. Light them in the right order.",
					"options": ["White", "Gold", "Blue", "Rose"], "answer": ["Blue", "Rose", "Gold", "White"],
					"fail": "The flames gutter and go out.",
					"then": [{"do": "flag", "flag": "memory_chapel"}, {"do": "give", "item": "key_games"},
						{"do": "memory", "text": "A memory: rain on the chapel roof, the two of you soaked and laughing too loud. She squeezes your hand. 'Here,' she says. 'Let's get married here.' In the offering box: a key."}]}]},
			{"label": "Candles on the altar", "rect": [544, 390, 190, 130], "show_flag": "memory_chapel",
				"do": [{"do": "say", "text": "Four little flames. Nobody else comes in here."}]},
			{"label": "Pews", "rect": [156, 470, 414, 150],
				"do": [{"do": "say", "text": "Two people could sit here for hours and say nothing. You did, once."}]},
		],
	},

	# ---------- ground floor ----------
	"grand_staircase": {
		"name": "Grand staircase", "floor": "ground", "color": "#6e4b32", "open": true,
		"spots": [
			{"label": "Stain on the runner", "rect": [560, 560, 160, 80], "stages": [4, 6],
				"do": [{"do": "say", "text": "A dark stain on the red runner, the size of a paw. Someone has scrubbed at it. It didn't help."}]},
		],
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
			{"label": "Bell on the desk", "rect": [680, 380, 120, 80], "stages": [6, 6],
				"do": [{"do": "say", "text": "You ring. Nobody comes. Nobody has come for a long time."}]},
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
			{"label": "Your table", "rect": [380, 420, 300, 120], "hide_flag": "memory_table", "stages": [1, 5],
				"do": [{"do": "sequence",
					"prompt": "Set the table the way she liked it.",
					"options": ["Teacup", "Flower", "Soup spoon", "Fork", "Bread plate"],
					"answer": ["Soup spoon", "Bread plate", "Teacup", "Flower"],
					"fail": "No... that's not how she did it.",
					"then": [{"do": "flag", "flag": "memory_table"},
						{"do": "memory", "text": "A memory: she laughs as you knock over the sugar. Sunlight on white feathers. 'You'll never learn,' she says. You never did."}]}]},
			{"label": "Your table", "rect": [380, 420, 300, 120], "stages": [6, 6],
				"needs": "tea_tray", "fail": "The table is bare. She always said nothing is right without tea.",
				"do": [{"do": "take", "item": "tea_tray"}, {"do": "ending"}]},
			{"label": "Mrs Kowalska's place", "rect": [80, 300, 240, 120], "stages": [3, 3],
				"do": [{"do": "say", "text": "Her teacup is still warm. Her chair is empty. Tea is spilled across the cloth, in a long slow line toward the kitchen."}]},
			{"label": "Your table, set for two", "rect": [380, 420, 300, 120], "show_flag": "memory_table", "stages": [1, 5],
				"do": [{"do": "say", "text": "Two places, neatly set. Hers is so tidy."}]},
			{"label": "Empty chair", "rect": [940, 440, 240, 110], "stages": [2, 6],
				"do": [{"do": "say", "text": "Mr Badger's chair is empty. His napkin is still folded. The little brass sign says 'Table 2'."}]},
			{"label": "Mr Badger's chair", "rect": [940, 440, 240, 110], "stages": [1, 1],
				"do": [{"do": "say", "text": "Mr Badger is already tucking a napkin under his chin. 'There you are!'"}]},
		],
	},
	"kitchen": {"name": "Kitchen", "floor": "ground", "color": "#8d8676", "open": true, "doors": ["dining_room"],
		"spots": [
			{"label": "Stove", "rect": [760, 380, 230, 120], "stages": [1, 5],
				"do": [{"do": "say", "text": "Cold. The chef left hours ago, or years ago."}]},
			{"label": "Kettle on the stove", "rect": [760, 380, 230, 120], "stages": [6, 6], "hide_flag": "tea_made",
				"do": [{"do": "give", "item": "tea_tray"}, {"do": "flag", "flag": "tea_made"},
					{"do": "say", "text": "You make tea for two, the way she liked it: milk first, two sugars for her, none for you. Your paws still know how."}]},
			{"label": "Mrs Kowalska's cane", "rect": [300, 500, 120, 90], "stages": [3, 3],
				"do": [{"do": "say", "text": "Her cane, leaning by the back door. The spilled tea ends here. She never went anywhere without it."}]},
			{"label": "Kitchen table", "rect": [530, 460, 220, 140],
				"do": [{"do": "say", "text": "Breakfast for one, untouched. The toast went cold long ago."}]},
			{"label": "Copper pans", "rect": [280, 240, 230, 70],
				"do": [{"do": "say", "text": "Polished so bright you can see yourself. You look away."}]},
		],
	},
	"lounge": {
		"name": "Lounge", "floor": "ground", "color": "#5e3a3a", "open": true, "lock_stage": 6,
		"doors": [{"to": "pool_room", "label": "A narrow door"}], "back": "lobby",
		"spots": [
			{"label": "Sofa cushions", "rect": [80, 440, 260, 110], "stages": [2, 2], "hide_flag": "got_piece_1",
				"do": [{"do": "give", "item": "record_piece_1"}, {"do": "flag", "flag": "got_piece_1"},
					{"do": "say", "text": "Between the cushions: a sharp black shard. Part of a record."}]},
		],
	},
	"library": {"name": "Library", "floor": "ground", "color": "#4a3a2a", "key": "key_library", "lock_stage": 6, "back": "lobby",
		"spots": [
			{"label": "Armchair by the window", "rect": [780, 400, 200, 180], "hide_flag": "memory_chair",
				"do": [{"do": "flag", "flag": "memory_chair"}, {"do": "give", "item": "key_attic"},
					{"do": "memory", "text": "A memory: her last winter. She falls asleep in this chair, a book open on her lap. You put a blanket over her and don't wake her. You never woke her again."}]},
			{"label": "Armchair by the window", "rect": [780, 400, 200, 180], "show_flag": "memory_chair",
				"do": [{"do": "say", "text": "Her book is still on the arm of the chair. You can't read the title any more."}]},
			{"label": "Bookshelves", "rect": [230, 120, 210, 370],
				"do": [{"do": "say", "text": "Hundreds of books. You read all of them once. You don't remember any."}]},
		],
	},
	"music_room": {
		"name": "Music room", "floor": "ground", "color": "#5a3e4e", "open": true, "lock_stage": 6, "back": "lobby",
		"spots": [
			{"label": "Gramophone", "rect": [500, 420, 280, 110], "hide_flag": "memory_record",
				"needs": ["record_piece_1", "record_piece_2", "record_piece_3"],
				"fail": "The gramophone waits. You'd need a record. A whole one.",
				"do": [{"do": "take", "item": "record_piece_1"}, {"do": "take", "item": "record_piece_2"}, {"do": "take", "item": "record_piece_3"},
					{"do": "flag", "flag": "memory_record"},
					{"do": "memory", "text": "You fit the pieces together. It crackles, skips, then plays: 'Always Yours'. Your song. You remember her humming it. You can't remember her face."}]},
			{"label": "Gramophone", "rect": [500, 420, 280, 110], "stages": [5, 5], "show_flag": "memory_record", "hide_flag": "memory_dance",
				"do": [{"do": "give", "item": "key_library"}, {"do": "flag", "flag": "memory_dance"},
					{"do": "memory", "text": "The music was coming from here. A memory: a ballroom, your song. She leads, you step on her feet, she doesn't mind. 'Always yours,' she hums. In the record sleeve: the library key. Somewhere else, the music starts again."}]},
			{"label": "Gramophone", "rect": [500, 420, 280, 110], "show_flag": "memory_record",
				"do": [{"do": "say", "text": "The record turns and turns. The song loops, a little more broken each time."}]},
		],
	},
	"conservatory": {"name": "Glass conservatory", "floor": "ground", "color": "#4e6a4a", "open": true, "lock_stage": 4, "back": "lobby",
		"spots": [
			{"label": "Two chairs", "rect": [410, 390, 340, 220],
				"do": [{"do": "say", "text": "Two garden chairs, turned a little toward each other. Hers has the cushion."}]},
			{"label": "Lilies", "rect": [960, 450, 200, 190], "stages": [1, 2],
				"do": [{"do": "say", "text": "Her lilies. Someone still waters them every morning. Is it you?"}]},
			{"label": "Lilies", "rect": [960, 450, 200, 190], "stages": [3, 6],
				"do": [{"do": "say", "text": "The lilies have died. All of them, all at once, overnight."}]},
			{"label": "Hanging fern", "rect": [770, 170, 90, 130],
				"do": [{"do": "say", "text": "It turns slowly on its chain, though there is no wind in here."}]},
		],
	},

	# ---------- basement ----------
	"basement_hall": {
		"name": "Basement hall", "floor": "basement", "color": "#3e3a36", "open": true, "lock_stage": 6,
		"spots": [
			{"label": "Fur hat", "rect": [760, 520, 160, 90], "stages": [4, 5],
				"do": [{"do": "say", "text": "Mr Volkov's fur hat, upside down on the floor. He never took it off. Not even indoors."}]},
		],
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
			{"label": "Folded coat", "rect": [880, 300, 280, 100], "stages": [3, 4],
				"do": [{"do": "say", "text": "Captain Lindqvist's sea coat, folded neatly at the edge of the pool. The pockets are full of wet sand. There is no sand in this hotel."}]},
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
	"boiler_room": {"name": "Boiler room", "floor": "basement", "color": "#4a3328", "key": "key_boiler", "lock_stage": 5, "back": "basement_hall",
		"spots": [
			{"label": "Coal heap", "rect": [150, 470, 280, 130], "stages": [4, 4], "hide_flag": "got_pp2",
				"do": [{"do": "give", "item": "photo_piece_2"}, {"do": "flag", "flag": "got_pp2"},
					{"do": "say", "text": "In the coal, singed at the edge: a scrap of photograph. A grey sleeve."}]},
			{"label": "Boiler", "rect": [390, 230, 500, 240],
				"do": [{"do": "say", "text": "It breathes like something asleep. The needles all point at zero, but it's warm."}]},
			{"label": "Gauges", "rect": [780, 196, 200, 154],
				"do": [{"do": "say", "text": "Three dials. All of them stopped at twenty past nine."}]},
		],
	},
	"wine_cellar": {"name": "Wine cellar", "floor": "basement", "color": "#3d2630", "open": true, "lock_stage": 3, "back": "basement_hall",
		"spots": [
			{"label": "Candle", "rect": [510, 390, 110, 180],
				"do": [{"do": "say", "text": "Someone lit this candle. Nobody comes down here. Nobody but you."}]},
			{"label": "Wine rack", "rect": [40, 230, 200, 330],
				"do": [{"do": "say", "text": "One bottle has a ribbon round its neck: 1931. You were saving it for something. You never opened it."}]},
			{"label": "Barrels", "rect": [850, 430, 330, 170],
				"do": [{"do": "say", "text": "You knock. Hollow. Empty for years."}]},
			{"label": "Second rack", "rect": [810, 280, 230, 180], "stages": [2, 2],
				"do": [{"do": "say", "text": "Dust everywhere, except for one clean gap, the shape of a bottle. Mr Badger's favourite was a red from this shelf."}]},
		],
	},
	"laundry": {"name": "Laundry", "floor": "basement", "color": "#6f7478", "key": "key_laundry", "lock_stage": 5, "back": "basement_hall",
		"spots": [
			{"label": "Washing line", "rect": [280, 220, 730, 150], "stages": [4, 4], "hide_flag": "got_pp1",
				"do": [{"do": "give", "item": "photo_piece_1"}, {"do": "flag", "flag": "got_pp1"},
					{"do": "say", "text": "Pegged between two sheets: a scrap of photograph. A white wing."}]},
			{"label": "Washtubs", "rect": [370, 430, 390, 180],
				"do": [{"do": "say", "text": "Grey water. Something white turns slowly at the bottom. Just a shirt. Just a shirt."}]},
			{"label": "Mangle", "rect": [856, 340, 204, 160],
				"do": [{"do": "say", "text": "A grey suit, pressed flat. Yours. You're wearing it. Aren't you?"}]},
		],
	},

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
