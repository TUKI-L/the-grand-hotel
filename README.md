# The Grand Hotel (working title)

Godot 4.7, 2D point-and-click. Open `project.godot` in Godot and press F5.

## How it's built
- `scripts/rooms.gd`: every room, item and clickable spot as data. Add rooms and puzzles here.
- `scripts/game_state.gd`: stage (night), inventory, flags, unlocked rooms, autosave.
- `scripts/main.gd`: draws the current room and runs the actions.

## Unlocking, then locking
- A room is open from the start, or unlocks with its key.
- `lock_stage` makes it "forgotten" from that night on: the door shows "?" and won't open.

## Art
Put `art/rooms/<room_id>.svg` (or `<room_id>_s<stage>.svg`) here and it replaces the grey box.

## Debug keys
F1 previous night, F2 next night, F3 unlock all rooms, F4 new game.
