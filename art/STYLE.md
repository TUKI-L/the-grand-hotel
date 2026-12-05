# Art style guide (draft)

One shared guide so every SVG looks like the same game, whoever draws it.

## Canvas
- Rooms: `viewBox="0 0 1280 720"`, one fixed view, straight-on, slight depth (back wall + floor + side walls in perspective).
- Bottom 120 px (y 600-720) stays calm: the inventory bar sits there.
- Furniture stands ON the floor: legs/feet reach y 600-645 (in front of the wall line), never stop mid-wall. Wall things hang from something (rail, hook, nail).
- Draw the floor BEFORE furniture so it does not cover legs and shadows.
- Place things where they make sense; Claude moves the click `rect`s in `scripts/rooms.gd` to match the art afterwards. Keep feet above y 650 (inventory bar).

## Palette (neutral)
| Use | Colour |
|---|---|
| Darkest (outlines, shadows) | #1e1b18 |
| Dark wood / deep shadow | #3a322b |
| Mid wall | #6b6259 |
| Light wall / fabric | #a39a8e |
| Paper / highlights | #d8d0c2 |
| Brass / one warm accent | #b08d57 |
| Faded rose (her colour, use rarely) | #b9908a |
- Max 6-7 colours per room. Flat fills, no gradients except one soft vignette.
- Later stages: the same art, then less colour (desaturated `_s<stage>.svg` versions).

## Line and shape
- Outlines: stroke #1e1b18, 3 px for big shapes, 2 px for details. Round joins.
- Shapes slightly wonky, hand-made, not perfectly straight. Simple, chunky, readable.
- No text in the art except tiny signs (room numbers, labels), always readable.

## Detail (rooms should feel rich, not empty)
- Wallpaper: a real repeating motif (small damask/fleur shapes, diamonds or vines between stripes), not just bars. Draw it as repeated shapes, never `<pattern>` (Godot may not render it).
- Wear: water stains, peeling wallpaper corners, faded squares where frames used to hang, scuffs on wood.
- Trim: picture rail, ceiling cornice, skirting board, panel mouldings with highlight + shadow lines.
- Wood: grain lines on panels, floor planks with knots, a rug with a border and fringe.
- Small props: books, a clock, a glass, a hat on a hook, slippers. Keep them away from click areas unless they belong there.
- Light: a soft lamp glow (semi-transparent shape) and cast shadows under furniture.

## Depth (dimensionality)
- Pick one light source per room (window or lamp) and shade everything from it.
- Side walls darker than the back wall; dark shading in corners and along the ceiling line.
- Furniture shows its thickness: lit top/front, darker side face.
- Cast shadows on floor and wall behind objects: semi-transparent #1e1b18, pointing away from the light.
- Frames and shelves cast a small shadow on the wall below them.

## Mood
- 1930s hotel: wallpaper stripes, wood panels, brass fittings, lamps, frames.
- Quiet and a bit too still. Rooms feel lived in but slightly wrong.
- Inspiration only: the mood of small, eerie point-and-click rooms. Don't copy any game's art.

## Characters (TBD, Boss decides)
- Animals in 1930s evening wear. You: old fox, grey suit.
- Still to decide: full body or head and shoulders, how detailed the faces are.

## File rules
- Plain SVG, no external images, no fonts (draw letters as paths or use simple shapes), no scripts.
- Keep it under ~60 KB.
- No `<pattern>` elements. Gradients only for the vignette and lamp glow.
