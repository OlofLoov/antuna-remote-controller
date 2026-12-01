"""Write simple VRML bodies for parts whose vendor model is unusable, from
datasheet dimensions. KiCad reads VRML in units of 0.1 inch, x right,
y up the footprint (footprint y is down) and z up off the board.

  python3 hardware/pcb/lib/models/make_models.py

XKB_TS-1187A.wrl: 5.1 mm square, base 0.9 mm, cover to 1.2 mm, a 2.0 mm
stem to 1.7 mm (height code C), terminals on a 3.7 mm pitch (XKB drawing
TS-1187A-X-X-X rev A0).

ublox_NORA-B206.wrl: 10.4 x 14.3 x 1.9 mm on a 0.5 mm board (data sheet
UBXDOC-1023859458-38975 R04, figure 7), a shield over all but the antenna
end, which is the footprint's -y end.

LCSC's models for both state no license, and this repo is public, so
these stand in for them.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
U = 1 / 2.54  # mm to VRML units


def box(cx, cy, cz, sx, sy, sz, color):
    return (f"Transform {{ translation {cx*U:.4f} {cy*U:.4f} {cz*U:.4f} children [ Shape {{ "
            f"appearance Appearance {{ material Material {{ diffuseColor {color} specularColor 0.3 0.3 0.3 shininess 0.4 }} }} "
            f"geometry Box {{ size {sx*U:.4f} {sy*U:.4f} {sz*U:.4f} }} }} ] }}\n")


def prism(centre, axis, r, length, color, sides=16):
    """A cylinder as faces, since KiCad's VRML reader skips Cylinder nodes.
    centre in mm; axis "y" or "z"; length along the axis."""
    import math
    cx, cy, cz = centre
    pts = []
    for end in (-length / 2, length / 2):
        for n in range(sides):
            a = 2 * math.pi * n / sides
            u, v = r * math.cos(a), r * math.sin(a)
            if axis == "z":
                pts.append((cx + u, cy + v, cz + end))
            else:
                pts.append((cx + u, cy + end, cz + v))
    faces = [list(range(sides))[::-1], list(range(sides, 2 * sides))]
    for n in range(sides):
        m = (n + 1) % sides
        faces.append([n, m, sides + m, sides + n])
    coords = ", ".join(f"{x*U:.4f} {y*U:.4f} {z*U:.4f}" for x, y, z in pts)
    index = ", ".join(" ".join(str(i) for i in f) + " -1" for f in faces)
    return (f"Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} "
            f"specularColor 0.5 0.5 0.5 shininess 0.6 }} }} geometry IndexedFaceSet {{ solid FALSE "
            f"coord Coordinate {{ point [ {coords} ] }} coordIndex [ {index} ] }} }}\n")


def ts1187a():
    base, steel, brass, tin = "0.12 0.12 0.13", "0.62 0.63 0.66", "0.85 0.68 0.3", "0.8 0.8 0.82"
    parts = [box(0, 0, 0.45, 5.1, 5.1, 0.9, base),
             box(0, 0, 1.05, 4.6, 4.6, 0.3, steel),
             prism((0, 0, 1.45), "z", 1.0, 0.5, brass)]
    for x in (-3.0, 3.0):
        for y in (-1.85, 1.85):
            parts.append(box(x, y, 0.15, 1.0, 0.5, 0.3, tin))
    return "#VRML V2.0 utf8\n" + "".join(parts)


def nora_b206():
    board, shield = "0.1 0.45 0.2", "0.78 0.79 0.8"
    # Footprint y -8.05 (antenna end) .. 6.25, so model y -6.25 .. 8.05.
    # The shield covers 10.9 mm from the pad end.
    parts = [box(0, 0.9, 0.25, 10.4, 14.3, 0.5, board),
             box(0, -0.7, 1.2, 10.0, 10.7, 1.4, shield)]
    return "#VRML V2.0 utf8\n" + "".join(parts)


MODELS = {
    "XKB_TS-1187A.wrl": ts1187a,
    "ublox_NORA-B206.wrl": nora_b206,
}

if __name__ == "__main__":
    for name, make in MODELS.items():
        path = os.path.join(HERE, name)
        with open(path, "w") as f:
            f.write(make())
        print("wrote", os.path.relpath(path))
