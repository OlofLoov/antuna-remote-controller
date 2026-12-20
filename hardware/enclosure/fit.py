"""Check that the board fits the shell: no part of it may share space
with the front or the back half, and every switch must be reachable
through the front. The battery contacts and two AAA cells are checked the
same way, against both halves and the door.

    scripts/build-mockup.sh            # runs this after building

The board comes from `kicad-cli pcb export step`. That export leaves out
the parts whose models are VRML, so the switches and the radio module are
added here as boxes, with the sizes hardware/pcb/lib/models/make_models.py
draws them at. The module is taken at 2.0 mm tall, the top of the
tolerance in its data sheet.
"""

import sys
from pathlib import Path

from build123d import Align, Box, Compound, Cylinder, Pos, Rot, import_step

import mockup

# Size in x, y and z, and where the body's centre sits from the part's
# placement point in shell x and y, for the rotation each part has on the board.
SWITCH = "SW_Push_1P1T_XKB_TS-1187A"
BODIES = {
    SWITCH: ((5.1, 5.1, 1.7), (0.0, 0.0)),
    "ublox_NORA-B206": ((10.4, 14.3, 2.0), (0.0, -0.9)),
}
# Shared volume below this is the board's copper and mask touching the
# faces it rests on.
ALLOWED = 0.5  # mm3
# How far a cap goes down: the nub's play and the switch's longest travel.
PRESSED = 0.4  # mm


def board(step, placement):
    """The board and its parts, with the board's top at the split."""
    shape = import_step(str(step))
    box = shape.bounding_box()
    # The export's z = 0 is the board's bottom face.
    parts = [Pos(0, 0, mockup.SPLIT - mockup.BOARD) * solid for solid in shape.solids()]
    for row in mockup.rows(placement):
        if row["Package"] in BODIES:
            (sx, sy, sz), (dx, dy) = BODIES[row["Package"]]
            x, y = float(row["PosX"]) + dx, -float(row["PosY"]) + dy
            parts.append(mockup.at(x, y, mockup.SPLIT) * Box(sx, sy, sz, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return Compound(children=parts), box


def battery():
    """The three contact plates, as mockup.py places them, and two cells
    lying on the door between them."""
    m = mockup
    mid = m.WIDTH / 2
    items = {}
    face = (m.CONTACT_BACK + m.PLATE, m.BRIDGE_BACK - m.PLATE)
    for name, side in (("left contact", -1), ("right contact", 1)):
        x = mid + side * m.CELL_PITCH / 2
        plate = sorted((x + side * m.CONTACT_X[0], x - side * m.CONTACT_X[1]))
        tab = sorted((x + side * m.CONTACT_X[0], x + side * (m.CONTACT_X[0] + m.CONTACT_TAB[0])))
        y = (m.CONTACT_BACK, face[0])
        items[name] = (m.box(plate, y, (m.CELL_Z - m.CONTACT_Z / 2, m.CELL_Z + m.CONTACT_Z / 2))
                       + m.box(tab, y, (m.CELL_Z - m.CONTACT_TAB[1] / 2, m.CELL_Z + m.CONTACT_TAB[1] / 2)))
    items["bridge"] = m.box((mid - m.BRIDGE_X / 2, mid + m.BRIDGE_X / 2), (face[1], m.BRIDGE_BACK), m.BRIDGE_Z)
    # The cells lie against each other, in the middle of the bay's length.
    start = (face[0] + face[1] - m.CELL_L) / 2
    for name, side in (("left cell", -1), ("right cell", 1)):
        x = mid + side * (m.CELL_D / 2 + 0.05)
        items[name] = m.at(x, start, m.CELL_Z + 0.05) * Rot(90, 0, 0) * Cylinder(
            m.CELL_D / 2, m.CELL_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return items


def main():
    step, placement = Path(sys.argv[1]), Path(sys.argv[2])
    front, back, door = mockup.build(placement)
    pcb, box = board(step, placement)
    print(f"board: x {box.min.X:.1f} to {box.max.X:.1f}, y {-box.max.Y:.1f} to {-box.min.Y:.1f} mm")
    bad = False
    for name, half in (("front", front), ("back", back)):
        for item in pcb.children:
            shared = half & item
            volume = shared.volume if shared else 0.0
            if volume > ALLOWED:
                at = shared.bounding_box()
                print(f"{name} half and the board share {volume:.1f} mm3 around "
                      f"x {at.min.X:.1f} to {at.max.X:.1f}, y {-at.max.Y:.1f} to {-at.min.Y:.1f}, "
                      f"z {at.min.Z:.1f} to {at.max.Z:.1f}")
                bad = True
    if bad:
        sys.exit("the board does not fit the shell")
    print("the board fits: no part of it touches the front or the back half")
    for name, item in battery().items():
        for part, half in (("front half", front), ("back half", back), ("door", door)):
            shared = half & item
            volume = shared.volume if shared else 0.0
            if volume > 0.05:
                at = shared.bounding_box()
                print(f"the {name} and the {part} share {volume:.2f} mm3 around "
                      f"x {at.min.X:.1f} to {at.max.X:.1f}, y {-at.max.Y:.1f} to {-at.min.Y:.1f}, "
                      f"z {at.min.Z:.1f} to {at.max.Z:.1f}")
                bad = True
    if bad:
        sys.exit("the battery contacts or the cells do not fit the shell")
    print("the battery contacts and two AAA cells fit the bay with the door on")
    # The caps: at rest none may share space with the front half, the
    # board or another cap. Pressed, none may reach a part other than
    # its own switch.
    made = mockup.caps(placement)
    switches = set()
    for row in mockup.rows(placement):
        if row["Package"] == SWITCH:
            switches.add((round(float(row["PosX"]), 2), round(-float(row["PosY"]), 2)))

    def is_switch(item):
        c = item.bounding_box().center()
        return item.bounding_box().size.Z < 1.8 and (round(c.X, 2), round(-c.Y, 2)) in switches

    for name, part in made.items():
        others = [("the front half", front)] + [(f"the {n} cap", o) for n, o in made.items() if n != name]
        others += [("the board", item) for item in pcb.children]
        for what, other in others:
            shared = part & other
            if shared and shared.volume > 0.05:
                at = shared.bounding_box()
                print(f"the {name} cap and {what} share {shared.volume:.2f} mm3 around "
                      f"x {at.min.X:.1f} to {at.max.X:.1f}, y {-at.max.Y:.1f} to {-at.min.Y:.1f}, "
                      f"z {at.min.Z:.1f} to {at.max.Z:.1f}")
                bad = True
        pressed = Pos(0, 0, -PRESSED) * part
        for item in pcb.children:
            if is_switch(item):
                continue
            shared = pressed & item
            if shared and shared.volume > 0.05:
                at = shared.bounding_box()
                print(f"the {name} cap, pressed, reaches a part around "
                      f"x {at.min.X:.1f} to {at.max.X:.1f}, y {-at.max.Y:.1f} to {-at.min.Y:.1f}")
                bad = True
    if bad:
        sys.exit("a key cap does not fit")
    print(f"the {len(made)} key caps fit: clear of the front half, the board and each other, "
          f"at rest and pressed {PRESSED} mm")
    # Each switch's stem must be open to the front, so it can be pressed.
    shut = []
    for row in mockup.rows(placement):
        if row["Package"] == SWITCH:
            x, y = float(row["PosX"]), -float(row["PosY"])
            stem = mockup.rod(x, y, mockup.SPLIT, 1.0, 3.0)
            covered = front & stem
            if covered and covered.volume > 0.01:
                shut.append(row["Val"])
    if shut:
        sys.exit("the front covers the switch under: " + ", ".join(shut))
    print("every switch is open to the front through its key's opening")


if __name__ == "__main__":
    main()
