"""Where to put a character: python tools/place.py X Z
X = left/right (0 centre), Z = depth from the back wall (0..~3).
Prints the sprite rect [x, y, w, h] for scripts/rooms.gd (default room camera).
Characters are H_UNITS world units tall for the whole 200x420 canvas, feet at canvas y 405."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomkit
H_UNITS = 2.35   # whole canvas; an adult (head top ~y 45) is ~2.1 units, doors are 2.3
def place(x, z, size=1.0):
    fx, fy = roomkit.P(x, 0, z)
    scale = roomkit.F * H_UNITS * size / (roomkit.CAM_Z - z) / 420
    w, h = 200 * scale, 420 * scale
    return [round(fx - w / 2), round(fy - 405 * scale), round(w), round(h)]
if __name__ == "__main__":
    print(place(float(sys.argv[1]), float(sys.argv[2])))
