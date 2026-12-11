# The Grand Hotel (working title)

Godot 4.7.2, GDScript, 2D point-and-click puzzle game. Boss is a hobby dev.

## Working with Boss
- Boss comes up with the ideas, Claude builds. Ask open questions; only offer options when asked. Don't invent story/content without checking.
- Always number questions (continue from the last number used; we're at 94) so Boss can answer "31. yes".
- Casual tone. Money in euro. Be usage efficient: short replies, small slices, no re-explaining.
- Make sure the plan is clear before coding.
- Godot exe (console): `C:\Users\tukil\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`
  - Check: `--headless --path . --import`, then `--headless --path . --quit-after 120`
  - (`--check-only --script` on main.gd falsely reports "GameState not found": autoloads aren't loaded in that mode. Ignore.)

## Concept (all Boss's decisions)
- Inspired by the mood of The Caretaker's "Everywhere at the End of Time": 1930s hotel, decaying memory, looping old records. Don't use those tracks (copyrighted); use public domain 1920s-30s records with crackle and loops.
- You: an old fox in a grey suit who has lived in the hotel forever, losing their memory and sinking into depression.
- Every character is an animal in 1930s evening wear and costumes. 25-30 guests.
- Your partner: a swan who died years ago.
- Tone: sad and mysterious, sadder every night; much sadder from halfway through Stage 4.
- Look: cartoon-ish but not exactly, in the spirit of Rusty Lake's Cube Escape (inspiration, not a copy).
- Style: 2D point-and-click, one view per room, puzzles, inventory.
- Ending: you sit at your table in the dining room with two cups of tea; one stays untouched.
- Guests die as nights go on: none in Stage 1, one in Stage 2 (Mr Badger), then more each night, speeding up after 4.5. Deaths leave clues, leads, sometimes blood.
- Rooms unlock as you play, then lock again ("forgotten") as the memory fades.
- Lots of variety: every stage brings new stuff.
- Concept board (online): https://claude.ai/artifact/AthtABCoasKEAWqPH1347Q

### The 6 stages (one per night)
1. Warm: hotel full and lively, simple clearly labelled puzzles.
2. Odd: first guest gone, empty chair at dinner, clues span 2-3 rooms.
3. Looping: rooms move, corridors loop, labels fade, decoy memories.
4. Reshuffled: layout changes on every visit, faces become blank masks, puzzles in fragments.
5. Broken: abstract spaces, puzzles about following sound.
6. Empty: no real puzzles, a slow walk to the dining room (tea ending).

### Core loop (one night)
Wake in your room → explore → find memory objects → solve puzzle → memory flashback → sleep → next stage.

### Rooms (22 unique + corridors + guest rooms)
- Basement: pool room (also reachable through a narrow door in the lounge), boiler room, wine cellar, laundry
- Ground: lobby, dining room, kitchen, lounge, library, music room (gramophone), glass conservatory
- 1st floor: games room, kids' playroom, barber shop, writing and post room, small chapel
- 2nd floor: your room, linen closet, sun terrace (+ guest rooms 21 and 23)
- Top: clock tower attic, rooftop observatory
- The old lift connects floors (later: sometimes goes to the wrong floor)
- `lock_stage` plan (Claude picked, Boss may change): 3 playroom, barber, wine cellar; 4 games, conservatory, chapel, terrace, writing room; 5 boiler, laundry, linen, pool, observatory; 6 attic, library, lounge, music room. Never: your room, corridors, lobby, dining, kitchen, lift.

## What's built (passes the headless check, not playtested yet)
- `scripts/rooms.gd`: all rooms, items, spots, STAGE_GOALS as data.
- `scripts/game_state.gd` (autoload GameState): stage, room, inventory, flags, unlocked, autosave to user://save.json.
- `scripts/main.gd`: draws rooms (grey boxes, colour drains per stage), doors, spots, back arrow, inventory bar; code-entry panel; sequence-puzzle panel (click options in order).
- Spot fields: label, rect [x,y,w,h] in 1280x720, stages [min,max], needs (item or array), fail, hide_flag, show_flag, do [actions].
- Actions: say, give, take, flag, unlock, go, sleep, code {code, fail, then}, sequence {prompt, options, answer, fail, then}.
- Art hook: `art/rooms/<room_id>.svg` or `<room_id>_s<stage>.svg` replaces the grey box automatically.
- Debug keys: F1/F2 change night, F3 unlock all, F4 new game.

### Puzzles in (Boss approved)
- Stage 1: photo ("1931") → drawer code → glasses; luggage tags → hang 4 keys on hooks (Heron 12, Badger 23, Hare 21, Owl 9) → leftover pool key; menu card → set the table (spoon, bread plate, teacup, flower) → first swan memory; mosaic → pool valves (shell, fish, wave, moon) → white feather. Sleep requires memory_table + got_feather.
- Added (Claude, Boss said add all): N1 dollhouse model → ring under her chair; N2 show cufflink to Horváth (engine: guest `show`) → switchboard 21,16,9; N3 Room 21 mirror → suitcase, lift card → button panel B,2,G,1 → lost_floor (art alias "art"); N4 desk lamp + feather `cycle` → swan shadow.
- Stage 2: Mr Badger missing; note at reception + cufflink (7) + footprints (4) + table 2 → code 742 opens Room 23: blood stain, pocket watch "1931" (memories mixing), record piece. 3 record pieces (lounge, Room 23, pool drain) → gramophone plays "your song". Sleep requires got_watch + memory_record.

## Characters & guests (built)
- Sources `tools/characters/<id>.svg` (+ `<id>_sit.svg`), faces split by `tools/split_faces.py` into art/characters (`_sad/_scared/_laughing/_blank`). Brief: `tools/CHARACTERS.md` (v2 poses + recipe; templates badger.svg, pig_sit.svg).
- `tools/guests.py` = guest list (room, x/z, sit, stages, line) -> `scripts/guests.gd`. Species sizes in SIZE. `--preview`, `--check`.
- Occlusion: roomkit tags every part with depth; `tools/layers/<room>.json`; guests.py writes `art/rooms/occ/<room>__<id>.svg` (nearer furniture, drawn over that guest). Re-run room script, then guests.py.
- Engine draws a cast shadow per sprite. `sh tools/shots.sh [--night=N] rooms...` = in-game screenshots.
- Test: `godot --headless --path . res://tests/flow_test.tscn` plays Nights 1-6 to the ending.

## Nights 3-6 (built, Claude's picks, see DECISIONS.md)
- Engine: LOOPS (night 3), shuffled doors (4), lift wrong floor (3+), fade_text labels, blank masks (4+), `memory` flashback action, `ending` action, WAKE_TEXT, `scripts/sound.gd` procedural record (night 5: louder near SOUND_TARGET).

## Next steps
1. Boss reviews DECISIONS.md and playtests all nights. All 22 rooms have content; Esc = menu.
1b. Export works (templates installed): `godot --headless --path . --export-release "Windows Desktop" build/TheGrandHotel.exe`, then zip. build/ is gitignored.
2. Art: Boss wants a cheap model (Haiku) to draw SVGs from one shared style guide (palette, line weight, how animals look). Godot loads SVG directly. Redo weak key pieces with a stronger model.
3. Characters on screen (animals), memory flashback presentation.
4. Music/sound: public domain 78s, looped, more crackle per stage.

## Organisation
- Git repo, public on GitHub: https://github.com/TUKI-L/the-grand-hotel (push after commits). Commit after each working slice.
- New version for friends: `sh tools/release.sh 0.2.0 "notes"` (tests, builds, zips, tags, uploads a GitHub Release).
- Playtest mod (temporary): `scripts/playtest.gd` autoload, B = bug report (screenshot + state + comment), N = skip mission, M = skip night, into `playtest_reports/` next to the exe. Remove: delete the file + `Playtest=` line in project.godot.
- `WALKTHROUGH.md`: full solution for testers (Bulgarian), shipped in the zip as Walkthrough.txt. Update it when puzzles change.
- Hover outlines: room scripts' `r.spot` write `tools/polys/` (convex hull); hand-placed spots get `tools/auto_polys.py` (hull of drawn parts inside the rect). After room changes: room script → guests.py → auto_polys.py → build_rects.py. Guests get a sprite outline shader. Dev: `-- --glow` shows all outlines.
- `TODO.md`: task list + changelog. `PLAYTEST.md`: click-through checklist. `art/STYLE.md`: shared art guide.
- Assets: `art/rooms/`, `art/characters/`, `audio/music/`, `audio/sfx/`.
- Art workflow: rooms are Python scripts using `tools/roomkit.py` (3D boxes, high camera). Haiku writes room scripts from STYLE.md, Claude renders (headless Edge screenshot), checks and fixes, Boss reviews.
- Decided: neutral palette, guests are talkative (click → they talk), Stage 3 parked until art + sound basics.
