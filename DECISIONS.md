# Decisions Claude made while Boss was away (2026-12-06)

Boss asked for "the whole game in one run". All of these are Claude's picks: veto or change any of them.

## Story / memories (the swan)
- N1 table: she laughs as you knock over the sugar. N2 record: "Always Yours", you can't remember her face.
- N3 letter: you wrote "Meet me in the chapel at nine", never posted it, proposed in person.
- N3 chapel: rain on the roof, she says "Let's get married here".
- N3 games room: a DECOY memory (winning at billiards), and you realise it isn't yours. Optional.
- N4 photo: you rebuild the torn pier photo, but her face is blank.
- N4 observatory (2nd half, sadder): she names the Swan constellation (Cygnus) as hers: "Look for me there, after." You laughed.
- N5 dance: the ballroom, she leads, hums "Always yours".
- N5 library: her last winter, asleep in the armchair, "You never woke her again" (how she died).
- N6: the walk to the dining room, then the ending (two cups of tea, one untouched) and back to the title.

## Who disappears (deaths)
- N2 Mr Badger (as before). N3 Mrs Kowalska (warm tea, spilled toward the kitchen) and Captain Lindqvist (sea coat with sand by the pool).
- N4 Mr Volkov (fur hat in the basement), Mrs Heron, Mrs Gallagher. A stain on the grand staircase runner.
- N5 only Miss Hare, Old Owl, Monsieur Fabre and Miss Mori are left. N6 nobody.

## Puzzles per night
- N3: envelope under your door → post-room key → pigeonholes (letter) → put the letter's words in order → chapel key → candles in the window's colour order (blue, rose, gold, white) → memory + games room key.
- N4: porter's key ring outside your door (laundry, boiler, linen keys) → 3 photo scraps (washing line, coal heap, linen shelves) → frame in your room (you, her, the pier) → tower keys → observatory: star chart → telescope Deneb, Sadr, Gienah, Albireo.
- N5: no labels. Follow the music: louder the closer you are (music room, then the library).
- N6: no puzzles.

## Mechanics
- N3: the writing room, chapel and guest wing "loop" you back the first time(s). The lift can stop at the wrong floor from N3 on.
- N4: doors sometimes lead to a different room. Faces are blank masks (the face is simply removed).
- Labels (room titles and hover names) lose letters on N3-4 and are gone on N5-6.
- Memories are shown as a fade-to-black flashback with the text.
- Sound: no files yet. A procedural music-box waltz (our own tune) on a crackling record that gets slower, more out of tune and skips more each night. Swap in real public-domain 78s later (needs Boss's OK to download).
- Your room number: never said; the pigeonhole is just "yours".

## Art / staging
- Guests sit: Herr Brandt + Mrs Kowalska (back-left table), Mrs Halvorsen (back-right table), Count Moretti (lounge sofa), Old Owl + Prof. Pappas (their armchairs). Mrs Demir stands, lost ("wrong table").
- Species sizes: bear/horse biggest, mouse smallest (tools/guests.py SIZE).
- Not drawn: art for the new nights' spots uses existing room art. Clickable areas were placed by eye (check they hit the right objects).

## Added 2026-12-09
- Guests talk differently on later nights: N3 confused/repeating, N4 blank masks ("A guest") that don't know you, N5 the last four guests point you toward the music (tools/guests.py NIGHT_LINES / LAST_WORDS).
- The 8 extra rooms (playroom, barber, cellar, conservatory, terrace, kitchen, attic, room 21) got small sad details; barber has a blood smear (Badger, N2); attic clock memory "twenty past nine" (optional, N5); N6 you make tea in the kitchen before the ending.
- Each night has its own screen effect; flashbacks are sepia with her faded figure; sound effects are made in code.

## Longer game (Boss: "make it 3 hours"), round 1: one extra required chain per night
- N1 garden: watering can (kitchen) → water her lilies (conservatory) → seed packet "Plant me where we sat" → planter on the sun terrace → memory of summer evenings.
- N2 Badger trail: barber's appointment book "Mr B., 11 o'clock, shave" (red ink) → wine cellar gap "rack 3, row 4" → kitchen cupboard code 1134 → his damp, torn glove.
- N3 true or false memory: Old Owl's diary (Room 9) "she in her blue scarf" → her deckchair: pick what she wore → the scarf blowing away, "Let it go".
- N4 her song: words in pieces (Room 21 mirror, Room 14 letters, lounge fireplace) → piano: "Always yours, when the band has gone home, and the lights are low." She wrote it; there was never a second verse.
- N5 the kettle whistling in the kitchen (a 3rd sound to follow): two cups every morning, "You still do."
- New swan drawing (Opus).

## Longer game round 2: a 4th chain each night + a longer Night 6
- N1 music box: dollhouse attic in the playroom (needs glasses) → tiny key → music box on the toy table → your first dance, "One, two, three."
- N2 his last walk: with the glove, retrace Mr Badger's route at his table (barber → cellar → kitchen → pool).
- N3 honeymoon: four postcards in the post room → put the trip in order on the games-room card table (Lisbon, Paris, Venice, Vienna) → "So you'll have them. For later."
- N4 her face: three sketches (pool tiles, Room 23 pillow, observatory desk) → draw her back into the photo (eyes, beak, smile); the lines fade again.
- N5: the attic clock (twenty past nine) is now required.
- N6: lay the white feather on her chair before the tea ending.
- New click areas were placed by eye on the existing art.

## Experience round (2026-12-09)
- Each night has a title card: The full house / The empty chair / The long corridor / Faces / The music / Tea.
- Going to sleep shows a page of the fox's diary, written out slowly; it gets more broken each night (misspellings and unfinished sentences on N4-5).
- Optional keepsakes of hers, one hidden each night 1-5: hairpin (conservatory fern), gardening glove (her conservatory chair), pressed lily (chapel pews), swan handkerchief (linen basket), ticket for two to the summer ball (lobby luggage). Finding all 5 adds a moment to the ending: "For a moment, her tea is warm."
- Text appears letter by letter.
