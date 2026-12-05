# Art style guide (draft)

One shared guide so every SVG looks like the same game, whoever draws it.

## Canvas
- Rooms: `viewBox="0 0 1280 720"`, one fixed view, straight-on, slight depth (back wall + floor + side walls in perspective).
- Bottom 120 px (y 600-720) stays calm: the inventory bar sits there.
- Clickable things go roughly where their `rect` is in `scripts/rooms.gd`, so the click areas line up.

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

## Mood
- 1930s hotel: wallpaper stripes, wood panels, brass fittings, lamps, frames.
- Quiet and a bit too still. Rooms feel lived in but slightly wrong.
- Inspiration only: the mood of small, eerie point-and-click rooms. Don't copy any game's art.

## Characters (TBD, Boss decides)
- Animals in 1930s evening wear. You: old fox, grey suit.
- Still to decide: full body or head and shoulders, how detailed the faces are.

## File rules
- Plain SVG, no external images, no fonts (draw letters as paths or use simple shapes), no scripts.
- Keep it under ~40 KB.
