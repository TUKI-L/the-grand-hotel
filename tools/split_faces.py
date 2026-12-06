"""Split character sources (tools/characters/<id>.svg, with <g id="face_neutral">,
face_sad, face_scared, face_laughing) into art/characters/<id>.svg (neutral) and
<id>_<face>.svg. Run: python tools/split_faces.py [ids...]"""
import glob, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
out_dir = os.path.join(here, "..", "art", "characters")
FACES = ["neutral", "sad", "scared", "laughing"]
pat = re.compile(r'[ \t]*<g id="face_(\w+)">.*?</g>\n?', re.S)
srcs = sys.argv[1:] or [os.path.basename(f)[:-4] for f in glob.glob(os.path.join(here, "characters", "*.svg"))]
for cid in srcs:
    s = open(os.path.join(here, "characters", cid + ".svg"), encoding="utf-8").read()
    found = set(m.group(1) for m in pat.finditer(s))
    for face in FACES:
        if face not in found:
            print("  missing face_%s in %s" % (face, cid))
            continue
        keep = pat.sub(lambda m: m.group(0) if m.group(1) == face else "", s)
        name = cid if face == "neutral" else "%s_%s" % (cid, face)
        open(os.path.join(out_dir, name + ".svg"), "w", encoding="utf-8").write(keep)
    open(os.path.join(out_dir, cid + "_blank.svg"), "w", encoding="utf-8").write(pat.sub("", s))   # night 4+: no face
    print(cid, "ok")
