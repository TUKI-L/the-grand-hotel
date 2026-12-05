"""Split + render a character: python tools/render_char.py <id> [<id> ...]
Writes <scratchpad>/char_<id>.png: full body (neutral) + the 4 faces zoomed. Read that png to check it."""
import os, subprocess, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
SP = r"C:\Users\tukil\AppData\Local\Temp\claude\s\014360821942\scratchpad"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ROOT = "file:///" + os.path.abspath(os.path.join(here, "..")).replace("\\", "/").replace(" ", "%20")
def shot(name):
    out = os.path.join(SP, "_c_%s.png" % name)
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=200,420",
                    "--force-device-scale-factor=2", "--screenshot=" + out,
                    ROOT + "/art/characters/%s.svg" % name], capture_output=True)
    return Image.open(out).convert("RGB")
for cid in sys.argv[1:]:
    subprocess.run([sys.executable, os.path.join(here, "split_faces.py"), cid])
    sheet = Image.new("RGB", (400 + 4 * 300, 840), (200, 196, 188))
    sheet.paste(shot(cid), (0, 0))
    for i, f in enumerate(["", "_sad", "_scared", "_laughing"]):
        top = 160 if cid.endswith("_sit") else 0   # seated heads sit lower
        head = shot(cid + f).crop((50, top, 350, top + 420)).resize((300, 420))
        sheet.paste(head, (400 + i * 300, 210))
    p = os.path.join(SP, "char_%s.png" % cid); sheet.save(p); print(p)
