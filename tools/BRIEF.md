# Brief for room-drawing agents

Game: "The Grand Hotel", a sad, mysterious 2D point-and-click set in a 1930s grand hotel. Every guest is an animal in evening wear (don't draw characters; rooms only). One fixed view per room, 1280x720.

## How to make a room
1. Read `tools/roomkit.py` (the API), `tools/corridor_2.py` (a short example with doors and stairs) and `tools/your_room.py` (an example with furniture and props).
2. Write `tools/<room_id>.py`. Start with:
   ```python
   import os
   from roomkit import *
   r = Room()
   OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "rooms", "<room_id>.svg")
   shell(r, wall=..., wall_lt=..., wall_dk=..., floor=..., paper=..., floor_kind=...)
   ...
   finish(r, OUT)
   ```
3. Run it from the project root: `python tools/<room_id>.py` (prints click rects).
4. Render it and LOOK at the picture (Read the png):
   `powershell -NoProfile -Command '& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --disable-gpu --hide-scrollbars --window-size=1280,720 --screenshot="C:\Users\tukil\AppData\Local\Temp\claude\s\014360821942\scratchpad\<room_id>.png" "file:///D:/claude%20games/aesthetic%20game/art/rooms/<room_id>.svg"'`
5. Fix what looks wrong, re-render, repeat (max ~4 rounds). Check especially:
   - nothing floats: furniture stands on the floor (y0 = 0) or on another object; wall things hang on a wall (z = 0 or on a side wall)
   - draw back to front: far things (small z) first, near things (big z) last
   - each object reads clearly (tops visible, lit top / darker side comes from `r.box`)
   - doors and click objects are big enough to click (at least ~60x60 px)
   - the bottom strip y > 645 is covered by the inventory bar: keep important stuff above it

## World coordinates
X left/right (0 = centre, walls at ±5 by default or ±width), Y height (0 = floor, ceiling 4.5), Z depth (0 = back wall, bigger = nearer). The floor is only visible up to about Z 3.4 (nearer is under the inventory bar). Side walls are visible from Z 0 to about 2.5 (wide room) or 5 (narrow room, width 3).

## Click areas (very important)
Every door and every clickable object needs `r.spot(KEY, corner_a, corner_b)` (back_door/side_door/arch/stairs do it for you with their `name`).
- Door KEY = the exact target room id given below (e.g. "lobby").
- Object KEY = the exact spot label given below (e.g. "Pile of luggage").
Use exactly the keys listed. Don't add others.

## Style
- Palette: only `C[...]` colours and `shade(color, k)`. Each room: one main wall colour + one accent, different from neighbouring rooms. No pure black or white.
- Rich detail: furniture with legs, rugs, frames, lamps (`wall_lamp`, `glow`), small props. 1930s: brass, velvet, wood panels, palms, chandeliers.
- Quiet, slightly too still, a little sad. No text in the art (a brass plate shape is fine).
- File size under ~120 KB.

## When done
Reply in one short paragraph per room: what you drew, and anything you could not fix. Do not edit files outside `tools/<room_id>.py` (and the generated svg/json).
