"""All guests in one place. Edit here, then run: python tools/guests.py
Writes scripts/guests.gd (spots merged into the rooms by main.gd).
  python tools/guests.py --preview lobby dining_room   -> scratchpad png with the guests pasted on the room art
Fields: id (art/characters/<id>.svg), name, room, x/z (where they stand, roomkit world coords),
stages [first, last night], face (neutral if empty), line (what they say when clicked),
sit=True: uses <id>_sit.svg (if drawn); x/z is then where their FEET are (in front of the seat)."""
import json, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from place import place

GUESTS = [
    # ---- lobby ----
    dict(id="badger", name="Mr Badger", room="lobby", x=2.75, z=2.05, stages=[1, 1],
         line="Mr Badger tips his hat. 'Evening, old friend. Same table tonight? Just like always.'"),
    dict(id="hound", name="Mr Archibald Pemberton", room="guest_wing", x=-0.7, z=0.9, stages=[1, 4],
         line="Mr Pemberton sighs through his jowls. 'Forty years I've checked in on this date. The porter still can't say my name.'"),
    dict(id="horse", name="Mr Cornelius Whitlock", room="basement_hall", x=-2.6, z=1.2, stages=[1, 4],
         line="'Whitlock. Boston.' He doesn't offer a hoof. 'They told me the band starts at nine. It's always nine here, isn't it?'"),
    # ---- dining room ----
    dict(id="pig", name="Herr Otto Brandt", room="dining_room", x=-2.5, z=0.85, sit=True, stages=[1, 4], face="laughing",
         line="Herr Brandt raises his glass. 'Prost! The soup tonight, mein Freund. You must try the soup.'"),
    dict(id="crow", name="Mrs Siobhan Gallagher", room="dining_room", x=3.2, z=0.5, stages=[1, 3],
         line="Mrs Gallagher doesn't lift her veil. 'I always dine in black. One gets used to it.'"),
    dict(id="tortoise", name="Mrs Halina Kowalska", room="dining_room", x=-1.7, z=0.85, sit=True, stages=[1, 2],
         line="Mrs Kowalska takes a long time to look up. 'Ah. You. You were younger yesterday.'"),
    dict(id="sheep", name="Mrs Ingrid Halvorsen", room="dining_room", x=2.1, z=0.85, sit=True, stages=[1, 4],
         line="'From Bergen,' says Mrs Halvorsen. 'The fjords are cold, but the people are colder. Here it is warm. Too warm.'"),
    # ---- lounge ----
    dict(id="stag", name="Count Aurelio Moretti", room="lounge", x=-2.9, z=2.55, sit=True, stages=[1, 4],
         line="Count Moretti bows a little too low. 'Buonasera. Your lady, she is not with you tonight?'"),
    dict(id="stoat", name="Madame Elena Popescu", room="lounge", x=1.6, z=0.6, stages=[1, 4],
         line="Madame Popescu smooths her wrap. 'In Bucharest we say: the clock in an old house runs backwards. Yours too, I think.'"),
    dict(id="wolf", name="Mr László Horváth", room="lounge", x=4.0, z=2.6, stages=[1, 4],
         line="Mr Horváth doesn't take his eyes off the door. 'Budapest. Business. Don't ask which business.'"),
    # ---- music room ----
    dict(id="peacock", name="Mrs Anjali Mehra", room="music_room", x=-3.2, z=1.0, stages=[1, 4],
         line="Mrs Mehra opens her fan halfway. 'Bombay is lovely in December. Why did I come here in December?'"),
    dict(id="cat", name="Monsieur Lucien Fabre", room="music_room", x=3.3, z=1.2, stages=[1, 5],
         line="Monsieur Fabre doesn't break character. He bows, and mimes a tear rolling down his cheek."),
    dict(id="hare", name="Miss Hare", room="music_room", x=1.2, z=0.5, stages=[1, 5],
         line="Miss Hare taps her foot. 'Put a record on, darling. Something we can dance to.'"),
    # ---- grand staircase ----
    dict(id="goat", name="Señor Rafael Castillo", room="grand_staircase", x=-3.2, z=1.2, stages=[1, 4],
         line="Señor Castillo lowers his mask. 'Sevilla. There is a masked ball tonight, no? There is always a ball.'"),
    dict(id="frog", name="Mr Wim de Vries", room="grand_staircase", x=3.2, z=1.0, stages=[1, 4],
         line="'De Vries, from Amsterdam!' He taps his boater. 'Is it summer? I packed for summer.'"),
    # ---- elsewhere ----
    dict(id="otter", name="Captain Erik Lindqvist", room="pool_room", x=3.2, z=1.8, stages=[1, 2],
         line="Captain Lindqvist stares at the water. 'Stockholm. I sailed for thirty years. I never liked water I couldn't see the bottom of.'"),
    dict(id="squirrel", name="Mr Angus MacLeod", room="lounge", x=0.9, z=3.0, stages=[1, 4],
         line="Mr MacLeod checks his watch twice. 'Inverness. I'm late for something. Can't for the life of me remember what.'"),
    dict(id="raccoon", name="Mr Tomáš Novák", room="guest_wing", x=0.5, z=1.6, stages=[1, 4],
         line="Mr Novák juggles nothing at all. 'Prague! The circus left without me. Now I stay here. Room 18. Or 19.'"),
    dict(id="bear", name="Mr Dmitri Volkov", room="basement_hall", x=2.6, z=1.2, stages=[1, 3],
         line="Mr Volkov fills the whole hall. 'Leningrad. I came down for the pool. Or the wine. Is very quiet down here, da?'"),
    dict(id="hedgehog", name="Mrs Leyla Demir", room="dining_room", x=3.8, z=2.2, stages=[1, 4],
         line="Mrs Demir clutches her bag. 'Istanbul. I sat at the wrong table. All the tables look the same.'"),
    # ---- in their own rooms (guest wing) ----
    dict(id="owl", name="Old Owl", room="room_9", x=-3.3, z=3.1, sit=True, stages=[1, 5],
         line="Old Owl blinks slowly. 'Come in, come in. I don't sleep much any more. Neither do you, I think.'"),
    dict(id="heron", name="Mrs Heron", room="room_12", x=-1.1, z=1.5, stages=[1, 3],
         line="Mrs Heron fixes her headband in the window's reflection. 'Knock next time, dear. A lady needs a moment.'"),
    dict(id="mouse", name="Miss Hanako Mori", room="room_14", x=-1.1, z=1.8, stages=[1, 5],
         line="Miss Mori bows. 'From Kyoto. I came to see the hotel my mother wrote about. It is smaller than in her letters.'"),
    dict(id="mole", name="Professor Aristides Pappas", room="room_16", x=-3.3, z=3.1, sit=True, stages=[1, 4],
         line="Professor Pappas peers at you through thick lenses. 'Athens. I study memory. Fascinating. Have we met?'"),
]


# Night 2: Mr Badger is gone and everyone saw a little of his last night.
# Together they give the route for his table: barber -> wine cellar -> kitchen -> pool.
N2 = dict(
    hound="Mr Pemberton lowers his voice. 'Badger? He went to the barber after dinner. Came out smelling of bay rum, pleased as anything.'",
    raccoon="Mr Novák stops juggling. 'Mr Badger? Fresh shave, he had. Then down the stairs. Always down, that one.'",
    owl="Old Owl turns her head all the way round. 'I heard him go by. Freshly shaved, humming. Nobody hums at that hour.'",
    heron="Mrs Heron sniffs. 'He passed my door with a nick on his chin. That barber's hands shake more every year.'",
    mouse="Miss Mori holds her teacup very still. 'I heard a bottle clink in the corridor, after eleven. I did not open the door.'",
    mole="Professor Pappas taps his temple. 'Habits, my friend. A shave first, always. A creature of habits leaves a trail of them.'",
    pig="Herr Brandt pushes his soup away. 'He did not even try the soup! He said a better bottle was waiting for him downstairs.'",
    tortoise="Mrs Kowalska takes a long time to answer. 'He went down to the cellar. For a bottle. Or was that his father? Someone did.'",
    crow="Mrs Gallagher doesn't look at the empty chair. 'Don't ask me. Ask the ones who were awake.'",
    sheep="Mrs Halvorsen frowns. 'Last I saw, he had a bottle under his arm and went in through the kitchen door. He never goes in the kitchen.'",
    hedgehog="Mrs Demir hugs her bag. 'Something dropped in the kitchen last night, I heard it. Soft. Like a glove.'",
    stag="Count Moretti nods at the narrow door. 'Il signor Badger went through there, very late. To swim! At his age!'",
    stoat="Madame Popescu smooths her wrap. 'Wet paw prints on the floor this morning. Everyone pretends not to see them.'",
    wolf="Mr Horváth keeps his eyes on the door. 'I saw nothing. I was watching the door all night, and nothing came through it.'",
    squirrel="Mr MacLeod checks his watch. 'Badger? Late, like me. Wasn't he going for a swim? Who swims at midnight?'",
    peacock="Mrs Mehra fans herself. 'He smelled of shaving soap and wine. A strange perfume for a gentleman.'",
    cat="Monsieur Fabre mimes a razor at his chin, then a bottle, then wipes his paws. He points down.",
    hare="Miss Hare pouts. 'He promised me a dance. Then he trotted off to the barber instead. Men.'",
    goat="Señor Castillo lifts his mask. 'He came down these stairs at eleven, with a bottle. Like a man going to a party alone.'",
    frog="Mr de Vries scratches his head. 'Ja, Mr Badger asked me the way to the wine cellar! As if he didn't know it.'",
    horse="'He came through here at eleven,' says Whitlock. 'From the wine cellar, with a bottle. I keep track of who drinks.'",
    bear="Mr Volkov grumbles. 'Badger took the good bottle from rack three. Is rude. Then he goes up to kitchen, I hear him.'",
    otter="Captain Lindqvist stares at the drain. 'The water was moving this morning. Nobody swims here at night. Nobody should.'",
)


# More lines: clicking a guest again gives the next one (it cycles). Night 1 starts with "line", night 2 with N2.
MORE = dict(
    badger={1: ["'Room 23, same as every year. I'd know that door in the dark.' He chuckles. 'Might have to, the way the bulbs go.'",
                "Mr Badger lowers his voice. 'Do you hear the clocks? All slightly wrong. I like a hotel that doesn't rush you.'"]},
    hound={1: ["'The luggage in the lobby has name tags, you know. Mine says PEMBERTON. Spelled correctly, for once.'",
               "He sniffs the air. 'Lilies. Someone used to keep lilies in the glass house. They'll be thirsty by now.'"],
           2: ["'Room 23 has gone very quiet. Badger snores like a steam engine, usually. Not a sound last night.'",
               "'I've told the porter. The porter wrote it down. The porter has written down a great many things and found none of them.'"]},
    horse={1: ["'The pool's downstairs, through there. Locked. Everything worth seeing in this hotel is locked.'",
               "Whitlock checks his pocket watch against the wall clock. Then against the other wall clock. He sighs."],
           2: ["'The cellar door was open this morning. Nobody closes doors in this place. Nobody closes anything.'",
               "'If you're playing detective, sir, start where the drinking starts. It usually ends there too.'"]},
    pig={1: ["'Your table is set wrong tonight, mein Freund. Read the menu card, the little one. She always read it first.'",
             "Herr Brandt dabs his chin. 'Mrs Kowalska has told me the same story four times. It gets better every time.'"],
         2: ["'Table 2 is empty. In thirty years Badger has never missed the soup. Never!'",
             "He stirs his soup and doesn't eat it. 'It tastes of nothing tonight. Everything tastes of nothing tonight.'"]},
    crow={1: ["'I sit near the door. One likes to see who leaves.'",
              "Mrs Gallagher looks at your empty chair. Then at you. She says nothing, which is worse."],
          2: ["'He's the first. He won't be the last. I've seen hotels like this before.'",
              "'You keep a chair for her too. Don't think I haven't noticed. I notice everything in black.'"]},
    tortoise={1: ["'This hotel used to have a band. Twelve players. Or was it two? I always count the trumpets twice.'",
                  "'Mr Brandt keeps telling me about his soup. I keep pretending I haven't heard. We're very happy.'"],
              2: ["'Badger was a boy here once, you know. Ran up and down the stairs. Or was that you?'",
                  "She looks at the empty chair for a long time. 'People leave so quickly these days. It took me years to arrive.'"]},
    sheep={1: ["'The conservatory is so warm I could cry. In Bergen we'd sell tickets to it.'",
               "'Your lady, the white one. She used to water the lilies at this time of night. I'm sure of it.'"],
           2: ["'I told Mrs Demir what I saw. She said I was imagining it. I don't imagine. I'm Norwegian.'",
               "'Something is wrong in this hotel tonight. The wool on my neck knows it before I do.'"]},
    stag={1: ["'The narrow door behind me goes down to the pool. Mosaics on the floor, so pretty. They tell you which way to turn things.'",
              "Count Moretti lowers his voice. 'Madame Popescu is not a real madame. And I, of course, am not a real count. Shh.'"],
          2: ["'A man goes swimming at midnight and does not come back. In Venezia we would call this an opera.'",
              "'You look tired, amico. Like a man who has been asking too many questions to people who cannot answer.'"]},
    stoat={1: ["'Mr Horváth watches the door all night. I watch Mr Horváth. Somebody must.'",
               "'Have you been to the playroom upstairs? The dollhouse has an attic. Children always hide their treasures in the attic.'"],
           2: ["'Mr Horváth says he saw nothing. Mr Horváth always says he saw nothing. That's how I know he saw something.'",
               "'In Bucharest, when someone disappears, we set a plate for them. Just in case. Here they just fold the napkin.'"]},
    wolf={1: ["'The Countess, the stoat. She thinks I don't see her watching me. I see everything from this corner.'",
              "Mr Horváth flicks his ash into a teacup. 'You walk like a man looking for something he's already lost.'"],
          2: ["'Don't look at me like that. I didn't touch him. I don't touch anybody.'",
              "'Ask the barber. Barbers know who's going somewhere. Nobody gets a shave to stay in bed.'"]},
    squirrel={1: ["'What time is it? No, don't tell me. Every clock in here says something different anyway.'",
                  "'I've been meaning to go to the sun terrace all week. Two deckchairs out there, side by side. Nobody ever sits in them.'"],
              2: ["'I was supposed to meet Badger for a drink at eleven. Or did I dream that? I always dream I'm late.'",
                  "He checks his watch, shakes it, checks it again. 'Stopped. Twenty past something. Funny, mine did that too last week.'"]},
    peacock={1: ["'Miss Hare dances with everyone. Everyone except the gentleman in the corner. Wise girl.'",
                 "'The gramophone sounds tired tonight. Records wear out, you know. Like everything that's played too often.'"],
             2: ["'He gave me a compliment last night. About my feathers. I'll miss that. Nobody else here notices feathers.'",
                 "Mrs Mehra closes her fan with a snap. 'Three pieces of a record, scattered about. Someone broke your song, dear.'"]},
    cat={1: ["Monsieur Fabre mimes opening a little drawer with a key. Then he mimes squinting. Then glasses. He looks very pleased.",
             "He mimes a waltz with an invisible partner. Halfway through, he lets her go and stares at his empty paws."],
         2: ["Monsieur Fabre mimes a record breaking in three. He holds up three fingers, then points: here, up, down.",
             "He mimes knocking on a door. Nobody answers. He knocks again, softer."]},
    hare={1: ["'Dance with me? No? You never do any more. You used to, with her. The whole room watched.'",
              "'My room's 21, next to yours, silly. My key's on the hook downstairs, if somebody hung it right.'"],
          2: ["'The gramophone won't play. Someone smashed the record. Find the pieces and I'll forgive everyone.'",
              "'Mr Badger stepped on my toes every single Thursday. I'd give anything for a sore toe tonight.'"]},
    goat={1: ["'Every night there is a masked ball, and every night I am the only one in a mask. Curious, no?'",
              "'The staircase is the best seat in the house. You see who goes up, who comes down. And who doesn't.'"],
          2: ["'I counted everyone going up last night. I counted fewer coming down. I am very good at counting.'",
              "He turns the mask over in his hooves. 'Soon everyone will need one of these. You'll see.'"]},
    frog={1: ["'Amsterdam has canals, this hotel has corridors. Both go round and round and you end up where you started.'",
              "'Your watch, sir? Mine says June. The calendar says December. The radiator says August.'"],
          2: ["'Mr Badger asked me the way, and I sent him to the wine cellar. Downstairs, I said. Always downstairs. Was that wrong?'",
              "'I've packed my suitcase. Not to leave. Just to feel like I could.'"]},
    otter={1: ["'The valves on the wall. Four of them. The mosaic shows which. My father taught me: read the floor before you turn the wheel.'",
               "'Thirty years at sea and I've never once seen the bottom of the ocean. I'd like to see the bottom of this pool.'"],
           2: ["'I've been down here since dawn. The drain keeps something. Water always keeps something.'",
               "'The wet prints go to the service door. Not back up to the lounge. Who walks out of a pool into the dark?'"]},
    raccoon={1: ["'You want a trick? Pick a card. Any card. Oh. I've forgotten the cards. And the trick.'",
                 "'Room 18 or 19. The keys on the hooks downstairs don't have my name. Nobody ever writes my name.'"],
             2: ["'Badger gave me a coin once. Real silver. I still have it. Or I had it. Juggled it away.'",
                 "'There's a new code on Room 23. Lots of doors here have new codes. Mine doesn't even have a door.'"]},
    bear={1: ["'The wine cellar is that way. Do not tell Mr Whitlock. He counts the bottles. And the drinkers.'",
              "'In Leningrad the winters are dark. Here it is always night. I am feeling at home.'"],
          2: ["'Rack three, row four. My favourite bottle. Gone! I will write a very angry letter. In my head.'",
              "Mr Volkov sits on the bottom step. 'Badger was good man for chess. Always lost. Always smiled. Is rare.'"]},
    hedgehog={1: ["'Do you know which table is mine? They all have little numbers. I can never read the little numbers.'",
                  "'Mrs Halvorsen told me the conservatory has lilies. I don't like lilies. They look at you.'"],
              2: ["'Mrs Halvorsen saw him go into the kitchen. I heard something fall. Between us, we are one good witness.'",
                  "She holds her bag tighter. 'If people can disappear, so can bags. I'm keeping mine.'"]},
    owl={1: ["'I keep a diary. Every night the same entry. One day it will be true.'",
             "'Your swan used to sit with me when she couldn't sleep. We'd look at the stars. She knew all their names.'"],
         2: ["'Badger and I came here the same summer. 1931. Everyone came in 1931. Nobody remembers leaving.'",
             "'Don't be frightened of what you find tonight. Be frightened of what you forget.'"]},
    heron={1: ["'My key is number 12, darling. On the hook, if that clumsy porter put it back.'",
               "'Miss Hare plays her records too loud. I can hear them through two walls and a lifetime.'"],
           2: ["'That barber. Bay rum and blood. I told him. I said, your hands are going, Ernesto.'",
               "She smooths a feather that isn't out of place. 'We're getting fewer. You can feel it in the corridors.'"]},
    mouse={1: ["'My mother wrote that the hotel had a little chapel. And a pool with a mosaic floor. She wrote about everything twice.'",
               "'The playroom upstairs has a dollhouse of this hotel. Every room. I looked for my mother's room. I couldn't find it.'"],
           2: ["'The corridor carpet. Something glinted there this morning. Small and silver. I did not touch it.'",
               "'In Kyoto, when a guest leaves without saying goodbye, we leave the door open one night. Here they changed the code.'"]},
    mole={1: ["'The memory, it is a hotel. Rooms open, rooms close. Some you never find again.'",
              "'A year is a good key, my friend. People write them on the backs of photographs and use them for everything.'"],
          2: ["'Your friend is gone and you are counting things. Good. Counting is how the mind holds on.'",
              "'A cufflink, footprints, a table. Three numbers make a code. I study memory, not locks, but they are cousins.'"]},
)



# Night 2: show a guest something and they tell you more (engine: spot "show").
SHOW = dict(
    wolf={"item": "cufflink", "flag": "horvath_talked", "do": [{"do": "flag", "flag": "horvath_talked"}, {"do": "say", "text":
          "Mr Horváth sees Mr Badger's cufflink and his ears go flat. 'All right. I saw him. At the telephone at reception, before midnight. Three calls: the lady who taught him to dance, the professor who studies memory, and the old bird he came here with in 1931. Then he went towards the water. Happy?'"}]},
)


def talk(lines):
    """One line: a plain say. More: the engine cycles through them, one per click."""
    return {"do": "say", "text": lines[0]} if len(lines) == 1 else {"do": "talk", "lines": lines}


def sprite_id(g):
    if g.get("sit") and os.path.exists(os.path.join(here, "characters", g["id"] + "_sit.svg")):
        return g["id"] + "_sit"
    return g["id"]


# How big each species is, relative to the canvas (1.0 = a tall adult, ~2.1 m with hat).
SIZE = dict(bear=1.12, horse=1.12, stag=1.06, heron=1.0, wolf=1.0, hound=0.95, goat=0.95, fox=0.95,
            badger=0.86, pig=0.9, sheep=0.88, peacock=0.9, crow=0.85, cat=0.85, hare=0.85, otter=0.85,
            tortoise=0.8, raccoon=0.8, owl=0.8, stoat=0.7, frog=0.7, squirrel=0.66, hedgehog=0.6,
            mole=0.72, mouse=0.55, swan=0.95)


def rect(g):
    return place(g["x"], g["z"], SIZE.get(g["id"], 0.9))


def depth(g):
    """How deep the guest's body is: feet for standing, the seat (a bit behind the feet) for sitters."""
    return g["z"] - (0.3 if g.get("sit") else 0.0)


NUM = re.compile(r'(-?\d+\.?\d*)[ ,](-?\d+\.?\d*)')


def write_occluder(g):
    """Room parts nearer than the guest, clipped to the guest's sprite: drawn over the sprite."""
    f = os.path.join(here, "layers", g["room"] + ".json")
    if not os.path.exists(f):
        return ""
    lay = json.load(open(f, encoding="utf-8"))
    x, y, w, h = rect(g)
    keep = []
    for z, part in lay["parts"]:
        if z <= depth(g) + 0.05:
            continue
        m = re.search(r'points="([^"]+)"', part)
        if m:
            ps = [(float(a), float(b)) for a, b in NUM.findall(m.group(1))]
            if ps and (max(p[0] for p in ps) < x or min(p[0] for p in ps) > x + w or
                       max(p[1] for p in ps) < y or min(p[1] for p in ps) > y + h):
                continue
        keep.append(part)
    name = "%s__%s.svg" % (g["room"], g["id"])
    out = os.path.join(here, "..", "art", "rooms", "occ", name)
    if not keep:
        if os.path.exists(out):
            os.remove(out)
        return ""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720"><defs>'] + lay["defs"] + [
        '<clipPath id="gclip"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath></defs><g clip-path="url(#gclip)">' % (x, y, w, h)] + keep + ["</g></svg>"]
    open(out, "w", encoding="utf-8").write(chr(10).join(svg))
    return "res://art/rooms/occ/" + name


# What guests say on later nights (Claude's draft, see DECISIONS.md). {n} = their name.
NIGHT_LINES = {
    3: ["{n} starts to say good evening, stops, and starts again. And again.",
        "'Have we been introduced?' asks {n}. 'You look like someone I used to know.'",
        "{n} is counting the doors on the corridor. 'There were more yesterday. Or fewer.'",
        "{n} smiles too long. 'Lovely night. Lovely night. Lovely night.'",
        "{n} holds out a paw to shake yours, then forgets why and puts it away.",
        "'Is it Thursday?' asks {n}. 'It's been Thursday for a very long time.'",
        "{n} points down the corridor. 'Don't go that way. It comes back.'",
        "{n} hums your song, the one from the gramophone, but gets the ending wrong."],
    4: ["The face is smooth and blank. A voice like {n}'s says: 'Do I know you, sir?'",
        "No face, just a mask. It turns toward you and says nothing at all.",
        "'I've forgotten my room,' says the mask that used to be {n}. 'I've forgotten my name.'",
        "The mask tilts. 'She was looking for you,' it says. 'Or was it you looking for her?'",
        "The mask hums a waltz, very quietly, and stops when you come closer.",
        "'Which room is yours?' asks the mask. 'Which room is mine? Which room is she in?'",
        "A voice behind the mask laughs at a joke you didn't hear.",
        "The mask leans in. 'Everyone in this hotel is waiting for someone. Who are you waiting for?'"],
}
LAST_WORDS = {   # night 5: the last four guests
    "hare": "Miss Hare isn't dancing any more. 'The band went home,' she whispers. 'Can you hear the music, though? Follow it, darling.'",
    "owl": "Old Owl's mask is cracked down the middle. 'Soon it will just be you,' she says kindly. 'That's all right. It was always going to be.'",
    "cat": "Monsieur Fabre mimes a record, turning and turning. He points: the music is somewhere else.",
    "mouse": "Miss Mori bows very low. 'My mother's letters said the hotel was full of music. It still is. Can you hear it?'",
}


def write_gd():
    by_room = {}
    for g in sorted(GUESTS, key=lambda g: g["z"]):       # far guests first, so near ones draw on top
        s = {"label": g["name"], "sprite": sprite_id(g), "rect": rect(g), "stages": [g["stages"][0], min(g["stages"][1], 1 if g["id"] in N2 else 2)],
             "do": [talk([g["line"]] + MORE.get(g["id"], {}).get(1, []))]}
        if g.get("face"):
            s["face"] = g["face"]
        occ = write_occluder(g)
        if occ:
            s["occ"] = occ
        s["_d"] = depth(g)
        by_room.setdefault(g["room"], []).append(s)
        if g["id"] in N2 and g["stages"][1] >= 2:
            n2 = dict(s, stages=[2, 2], do=[talk([N2[g["id"]]] + MORE.get(g["id"], {}).get(2, []))])
            if g["id"] in SHOW:
                n2["show"] = SHOW[g["id"]]
            by_room[g["room"]].append(n2)
        idx = GUESTS.index(g)
        for night in range(3, g["stages"][1] + 1):   # later nights: same spot, stranger words
            if night == 5:
                texts = [LAST_WORDS[g["id"]]] if g["id"] in LAST_WORDS else []
            else:
                lines = NIGHT_LINES.get(night, [])
                texts = [lines[(idx + k * 3) % len(lines)].format(n=g["name"]) for k in range(3)] if lines else []
            if not texts:
                continue
            later = dict(s, stages=[night, night], do=[talk(texts)])
            if night >= 4:
                later["label"] = "A guest"   # masks: you don't know who it is any more
            by_room[g["room"]].append(later)
    lines = ["class_name Guests", "extends RefCounted", "## GENERATED by tools/guests.py. Edit the guest list there.", "",
             "const SPOTS := {"]
    by_room = {k: sorted(v, key=lambda s: s["_d"]) for k, v in by_room.items()}
    for v in by_room.values():
        for s in v:
            del s["_d"]
    for room, spots in by_room.items():
        lines.append('\t"%s": [' % room)
        for s in spots:
            lines.append("\t\t%s," % json.dumps(s, ensure_ascii=False))
        lines.append("\t],")
    lines += ["}", "", "", "static func for_room(room: String) -> Array:", "\treturn SPOTS.get(room, [])", ""]
    open(os.path.join(here, "..", "scripts", "guests.gd"), "w", encoding="utf-8").write("\n".join(lines))
    print(len(GUESTS), "guests in", len(by_room), "rooms")


def preview(rooms):
    from PIL import Image
    SP = r"C:\Users\tukil\AppData\Local\Temp\claude\s\014360821942\scratchpad"
    EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    ROOT = "file:///D:/claude%20games/aesthetic%20game/art/"
    def shot(url, out, size):
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=%d,%d" % size,
                        "--default-background-color=00000000", "--screenshot=" + out, url], capture_output=True)
        return Image.open(out).convert("RGBA")
    ims = []
    for room in rooms:
        im = shot(ROOT + "rooms/" + room + ".svg", os.path.join(SP, "_r.png"), (1280, 720))
        for g in sorted([g for g in GUESTS if g["room"] == room], key=lambda g: g["z"]):
            x, y, w, h = rect(g)
            name = sprite_id(g) + ("_" + g["face"] if g.get("face") else "")
            c = shot(ROOT + "characters/" + name + ".svg", os.path.join(SP, "_g.png"), (200, 420)).resize((w, h))
            im.alpha_composite(c, (x, y))
        ims.append(im.convert("RGB").resize((640, 360)))
    sheet = Image.new("RGB", (1280, 360 * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * 640, (i // 2) * 360))
    sheet.save(os.path.join(SP, "guests.png"))
    print(os.path.join(SP, "guests.png"))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sys.argv[2:])
    else:
        write_gd()


def click_rect(g):
    """The part of a guest you can click: the middle half of the sprite (their body)."""
    x, y, w, h = rect(g)
    return [x + w // 4, y + h // 20, w // 2, h * 9 // 10]


def check():
    """Print guests whose click area covers a door or object in the art."""
    bad = 0
    for g in GUESTS:
        f = os.path.join(here, "rects", g["room"] + ".json")
        if not os.path.exists(f):
            continue
        gx, gy, gw, gh = click_rect(g)
        for key, (x, y, w, h) in json.load(open(f, encoding="utf-8")).items():
            if key == g["name"]:
                continue
            ox = min(gx + gw, x + w) - max(gx, x)
            oy = min(gy + gh, y + h) - max(gy, y)
            if ox > 0 and oy > 0 and ox * oy > 0.15 * w * h:
                print("  %-12s %-14s covers %s (%d%%)" % (g["id"], g["room"], key, 100 * ox * oy // (w * h)))
                bad += 1
    print("overlaps:", bad)


if __name__ == "__main__" and "--check" in sys.argv:
    check()
