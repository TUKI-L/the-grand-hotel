"""All guests in one place. Edit here, then run: python tools/guests.py
Writes scripts/guests.gd (spots merged into the rooms by main.gd).
  python tools/guests.py --preview lobby dining_room   -> scratchpad png with the guests pasted on the room art
Fields: id (art/characters/<id>.svg), name, room, x/z (where they stand, roomkit world coords),
stages [first, last night], face (neutral if empty), line (what they say when clicked),
sit=True: uses <id>_sit.svg (if drawn); x/z is then where their FEET are (in front of the seat)."""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from place import place

GUESTS = [
    # ---- lobby ----
    dict(id="badger", name="Mr Badger", room="lobby", x=3.66, z=1.87, stages=[1, 1],
         line="Mr Badger tips his hat. 'Evening, old friend. Same table tonight? Just like always.'"),
    dict(id="hound", name="Mr Archibald Pemberton", room="guest_wing", x=-0.7, z=0.9, stages=[1, 2],
         line="Mr Pemberton sighs through his jowls. 'Forty years I've checked in on this date. The porter still can't say my name.'"),
    dict(id="horse", name="Mr Cornelius Whitlock", room="basement_hall", x=-2.6, z=1.2, stages=[1, 2],
         line="'Whitlock. Boston.' He doesn't offer a hoof. 'They told me the band starts at nine. It's always nine here, isn't it?'"),
    # ---- dining room ----
    dict(id="pig", name="Herr Otto Brandt", room="dining_room", x=-2.5, z=0.85, sit=True, stages=[1, 2], face="laughing",
         line="Herr Brandt raises his glass. 'Prost! The soup tonight, mein Freund. You must try the soup.'"),
    dict(id="crow", name="Mrs Siobhan Gallagher", room="dining_room", x=3.2, z=0.5, stages=[1, 2],
         line="Mrs Gallagher doesn't lift her veil. 'I always dine in black. One gets used to it.'"),
    dict(id="tortoise", name="Mrs Halina Kowalska", room="dining_room", x=-1.7, z=0.85, sit=True, stages=[1, 2],
         line="Mrs Kowalska takes a long time to look up. 'Ah. You. You were younger yesterday.'"),
    dict(id="sheep", name="Mrs Ingrid Halvorsen", room="dining_room", x=2.1, z=0.85, sit=True, stages=[1, 2],
         line="'From Bergen,' says Mrs Halvorsen. 'The fjords are cold, but the people are colder. Here it is warm. Too warm.'"),
    # ---- lounge ----
    dict(id="stag", name="Count Aurelio Moretti", room="lounge", x=-3.4, z=2.4, sit=True, stages=[1, 2],
         line="Count Moretti bows a little too low. 'Buonasera. Your lady, she is not with you tonight?'"),
    dict(id="stoat", name="Madame Elena Popescu", room="lounge", x=1.6, z=0.6, stages=[1, 2],
         line="Madame Popescu smooths her wrap. 'In Bucharest we say: the clock in an old house runs backwards. Yours too, I think.'"),
    dict(id="wolf", name="Mr László Horváth", room="lounge", x=4.0, z=2.6, stages=[1, 2],
         line="Mr Horváth doesn't take his eyes off the door. 'Budapest. Business. Don't ask which business.'"),
    # ---- music room ----
    dict(id="peacock", name="Mrs Anjali Mehra", room="music_room", x=-3.2, z=1.0, stages=[1, 2],
         line="Mrs Mehra opens her fan halfway. 'Bombay is lovely in December. Why did I come here in December?'"),
    dict(id="cat", name="Monsieur Lucien Fabre", room="music_room", x=3.3, z=1.2, stages=[1, 2],
         line="Monsieur Fabre doesn't break character. He bows, and mimes a tear rolling down his cheek."),
    dict(id="hare", name="Miss Hare", room="music_room", x=1.2, z=0.5, stages=[1, 2],
         line="Miss Hare taps her foot. 'Put a record on, darling. Something we can dance to.'"),
    # ---- grand staircase ----
    dict(id="goat", name="Señor Rafael Castillo", room="grand_staircase", x=-3.2, z=1.2, stages=[1, 2],
         line="Señor Castillo lowers his mask. 'Sevilla. There is a masked ball tonight, no? There is always a ball.'"),
    dict(id="frog", name="Mr Wim de Vries", room="grand_staircase", x=3.2, z=1.0, stages=[1, 2],
         line="'De Vries, from Amsterdam!' He taps his boater. 'Is it summer? I packed for summer.'"),
    # ---- elsewhere ----
    dict(id="otter", name="Captain Erik Lindqvist", room="pool_room", x=-3.8, z=2.2, stages=[1, 2],
         line="Captain Lindqvist stares at the water. 'Stockholm. I sailed for thirty years. I never liked water I couldn't see the bottom of.'"),
    dict(id="squirrel", name="Mr Angus MacLeod", room="lounge", x=0.9, z=3.0, stages=[1, 2],
         line="Mr MacLeod checks his watch twice. 'Inverness. I'm late for something. Can't for the life of me remember what.'"),
    dict(id="raccoon", name="Mr Tomáš Novák", room="guest_wing", x=0.5, z=1.6, stages=[1, 2],
         line="Mr Novák juggles nothing at all. 'Prague! The circus left without me. Now I stay here. Room 18. Or 19.'"),
    dict(id="bear", name="Mr Dmitri Volkov", room="basement_hall", x=2.6, z=1.2, stages=[1, 2],
         line="Mr Volkov fills the whole hall. 'Leningrad. I came down for the pool. Or the wine. Is very quiet down here, da?'"),
    dict(id="hedgehog", name="Mrs Leyla Demir", room="dining_room", x=3.8, z=2.2, stages=[1, 2],
         line="Mrs Demir clutches her bag. 'Istanbul. I sat at the wrong table. All the tables look the same.'"),
    # ---- in their own rooms (guest wing) ----
    dict(id="owl", name="Old Owl", room="room_9", x=-3.3, z=3.1, sit=True, stages=[1, 2],
         line="Old Owl blinks slowly. 'Come in, come in. I don't sleep much any more. Neither do you, I think.'"),
    dict(id="heron", name="Mrs Heron", room="room_12", x=-1.1, z=1.5, stages=[1, 2],
         line="Mrs Heron fixes her headband in the window's reflection. 'Knock next time, dear. A lady needs a moment.'"),
    dict(id="mouse", name="Miss Hanako Mori", room="room_14", x=-1.1, z=1.8, stages=[1, 2],
         line="Miss Mori bows. 'From Kyoto. I came to see the hotel my mother wrote about. It is smaller than in her letters.'"),
    dict(id="mole", name="Professor Aristides Pappas", room="room_16", x=-3.3, z=3.1, sit=True, stages=[1, 2],
         line="Professor Pappas peers at you through thick lenses. 'Athens. I study memory. Fascinating. Have we met?'"),
]


def sprite_id(g):
    if g.get("sit") and os.path.exists(os.path.join(here, "characters", g["id"] + "_sit.svg")):
        return g["id"] + "_sit"
    return g["id"]


def rect(g):
    return place(g["x"], g["z"])


def write_gd():
    by_room = {}
    for g in sorted(GUESTS, key=lambda g: g["z"]):       # far guests first, so near ones draw on top
        s = {"label": g["name"], "sprite": sprite_id(g), "rect": rect(g), "stages": g["stages"],
             "do": [{"do": "say", "text": g["line"]}]}
        if g.get("face"):
            s["face"] = g["face"]
        by_room.setdefault(g["room"], []).append(s)
    lines = ["class_name Guests", "extends RefCounted", "## GENERATED by tools/guests.py. Edit the guest list there.", "",
             "const SPOTS := {"]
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
