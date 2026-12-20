"""Shell prototype of the Antuna Remote: three printed parts that screw
together around the board, to judge the grip, the joint and the battery door.

    scripts/build-mockup.sh            # writes hardware/enclosure/out/

- front: the key face and the side walls down to the board's top, with
  an opening over each key's switches. There are no caps yet: a finger
  or a pen presses the switches through the openings.
- back: the rest of the body, with a pocket for the board, a bay for two
  AAA cells with a slot for each battery contact, and six counterbored
  holes for M2 x 6 self-tapping screws.
- door: the battery door. Two tabs hook in at the bottom end and a sprung
  bar snaps in at the other.

The front prints with its face on the bed, the back and the door with
their outsides up, all without supports.

Shape and sizes are openspec/changes/define-keys-and-layout/design.md,
decisions 1, 2, 3, 10, 11 and 12. Key and screw positions come from the
board, in shell coordinates (x from the left, y from the top, in mm).
"""

import csv
import sys
from pathlib import Path

from build123d import (
    Align, Box, BuildSketch, Circle, Compound, Cylinder,
    Plane, Polygon, Pos, RectangleRounded, Rot, chamfer, export_step,
    export_stl, extrude, fillet, loft,
)

WIDTH, LENGTH = 40.0, 154.0
CORNER = 11.0          # front view, all four corners
BODY = 9.0             # thickness over the keys, front face at z = 0
BATTERY = 14.0         # thickness at the battery end
SWELL = (64.0, 96.0)   # the back swells from BODY to BATTERY between these
SHOULDER = 6.0         # rounding of the back's edges, the part the palm holds
FRONT_EDGE = 1.2       # chamfer on the front's edges: the face prints on the bed
WALL = 1.6             # side walls
FACE = 1.2             # front wall, over the switches

# Inside, from the key face down: front wall, room for the parts, then
# the board. The tallest part is the radio module, 1.9 mm give or take
# 0.1 in u-blox's data sheet. The two halves meet at the board's top.
ROOM = 2.5
SPLIT = -(FACE + ROOM)
GAP = 0.3              # around a key's cap in its opening
# Key caps. A TS-1187A's stem top is 1.7 mm above the board.
STEM_TOP = SPLIT + 1.7
CAP_PROUD = 1.5        # a cap's top above the key face
POWER_TOP = -0.3       # Power's top is below the key face
CAP_FLANGE = 0.8       # the flange under a cap: how far it reaches out, and its height
CAP_PLAY = 0.1         # between a cap's nub and its switch at rest
NUB = 3.0              # diameter of the nub over a switch's stem
SELECT_R = 6.5
SELECT_GAP = 0.4       # between select and the d-pad ring
RING_RECESS = -0.9     # top of the recess under the ring's inner edge
BOARD = 1.6            # JLCPCB's default thickness
BOARD_GAP = 0.3        # around the board's edge
BOARD_END = 100.0      # the board's bottom edge
RIB = 0.5              # the board rests this far off the back's floor
LEDGE = 0.8            # width of the step the board's edge rests on
BACK_WALL = 2.0        # back wall under the board
POST = 6.0             # screw posts in the back half
POST_DROP = 0.3        # the posts stop this far under the board: they print as bridges and may sag
# Thin beams between the posts, so the back wall's inside prints in short spans.
BACK_RIBS_Y = (13.0, 38.5)
SKIN = 0.2             # one layer left over each post's screw hole
# Across the front half, between the keys; the first runs between Power
# and the d-pad, the last stands on the wall between the board and the
# battery bay.
TOP_RIB_X = 11.0
FRONT_RIBS_Y = (21.2, 30.0, 42.0, 54.0, 66.0, 78.0, BOARD_END + 0.55)

# M2 x 6 self-tapping screws from the back: 2.0 mm under the head, through
# the board, 2.4 mm into a boss in the front half. The pilot is 0.5 mm
# deeper than the screw reaches.
SCREW_SEAT = SPLIT - BOARD - 2.0
THREAD = 2.4
SCREW_CLEAR, SCREW_HEAD, SCREW_PILOT, BOSS = 2.3, 4.2, 1.7, 4.6
BOARD_SCREWS = [(35.0, 25.0), (5.0, 52.0), (35.0, 68.0), (5.0, 82.0)]   # HOLES in build_board.py
END_SCREWS = [(4.6, 143.0), (35.4, 143.0)]


CELL_D, CELL_L = 10.5, 44.5
CELL_PITCH = 11.5      # between the contacts, and between the board's two wire holes
BAY_W = 2 * CELL_D + 0.4
DOOR = 1.6             # door thickness, flush with the back
DOOR_X = (7.6, 32.4)
DOOR_Y = (100.0, 149.2)
FIT = 0.2              # gap around the door
TAB = 0.5              # thickness of the door's two tabs
TAB_OUT = 1.0          # how far they reach past the door's end

# Battery contacts, Keystone catalog M75 pages 17 and 42. A spring
# (5204) and a button (5226) stand at the board's end, each a plate 9.2
# by 10.4 mm with a tab; here they lie on their sides, tabs pointing
# out to the side walls. The bridge (5213) stands at the bottom end:
# 21.0 by 9.5 mm once its two 1.5 mm legs are cut off, which a 14 mm
# body has no room for. All are 0.5 mm steel. Keystone gives 49.5 mm
# between the plates' faces for AAA cells.
PLATE = 0.5
SLOT = 1.0             # a plate's slot: the plate, its barbs and the print's tolerance
BETWEEN_PLATES = 49.5
CONTACT_WALL = 0.9     # between the board's pocket and the contacts, takes the springs' push
CONTACT_BACK = BOARD_END + BOARD_GAP + CONTACT_WALL
BRIDGE_BACK = CONTACT_BACK + PLATE + BETWEEN_PLATES + PLATE
CELL_Z = -BATTERY + DOOR + CELL_D / 2     # a cell lying on the door
CONTACT_X = (5.5, 4.9)     # from the contact's centre to the plate's tab edge and to its far edge
CONTACT_Z = 9.2
CONTACT_TAB = (6.6, 3.0)   # the tab's length and width
BRIDGE_X = 21.0
# The bridge's contacts are 3.5 mm from its edge towards the back and
# 6.0 mm from where the legs were. It sits 0.3 mm towards the back, to
# clear the front wall.
BRIDGE_Z = (CELL_Z - 0.3 - 3.5, CELL_Z - 0.3 + 6.0)
SLACK = 0.15           # around a plate's edges in its slot
LIP = (1.0, 0.6)       # in front of each upright edge of a plate: width and thickness
# A pole plate's lips, over its tab edge and over its far edge. The
# spring is 5.2 mm across on the catalog's drawing, 5.5 and 4.9 mm from
# those edges, so each lip stops 0.7 mm short of it.
POLE_LIP = (2.2, 1.6)
GRIP = 0.8             # the slot behind a pole plate's lips, for a 0.5 mm plate
GRIP_LEAD = 1.0        # at the split the slot is SLOT wide for this far
WIRE_X = (4.5, 6.5)    # a gap in the wall for each battery wire, and its mirror image
SPRING = 0.9           # the sprung bar at the door's top edge
NOSE = 0.4             # radius of the bar's snap
NOSE_OUT = 0.6         # how far the snap stands out of the door's edge, more than the door's play


def at(x, y, z=0.0):
    """Shell coordinates to model space: y runs down the remote."""
    return Pos(x, -y, z)


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def by_ref(path):
    return {row["Ref"]: (float(row["PosX"]), -float(row["PosY"])) for row in rows(path)}


def by_value(path):
    return {row["Val"]: (float(row["PosX"]), -float(row["PosY"])) for row in rows(path)}


def box(x, y, z):
    """A box from (x0, x1), (y0, y1) in shell coordinates and (z0, z1)."""
    return at(x[0], y[0], z[0]) * Box(x[1] - x[0], y[1] - y[0], z[1] - z[0],
                                       align=(Align.MIN, Align.MAX, Align.MIN))


def column(inset=0.0):
    """The front outline, moved inset mm inwards, as a tall prism."""
    with BuildSketch() as outline:
        RectangleRounded(WIDTH - 2 * inset, LENGTH - 2 * inset, CORNER - inset)
    return at(WIDTH / 2, LENGTH / 2) * extrude(outline.sketch, amount=40, both=True)


def slab(front=True, back=True):
    """The side profile swept across the width. With front or back off,
    that face is left far away."""
    far = 30.0
    top = [(-5, 0), (LENGTH + 5, 0)]
    bottom = [(LENGTH + 5, -BATTERY), (SWELL[1], -BATTERY), (SWELL[0], -BODY), (-5, -BODY)]
    if not front:
        top = [(-5, far), (LENGTH + 5, far)]
    if not back:
        bottom = [(LENGTH + 5, -far), (-5, -far)]
    # Drawn with x down the remote and y to the front, then stood on the
    # plane x = 0 and swept across the width.
    face = Polygon(*top, *bottom, align=None)

    def corners(points):
        return [v for v in face.vertices()
                if any(abs(v.X - x) < 1e-6 and abs(v.Y - y) < 1e-6 for x, y in points)]

    if back:
        face = fillet(corners(bottom[1:3]), 40.0)
    side = Plane(origin=(0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    solid = side.location * extrude(face, amount=WIDTH + 10)
    return Pos(-solid.bounding_box().min.X - 5, 0, 0) * solid


def body():
    """The outside: the outline cut to the side profile, edges rounded."""
    solid = column() & slab()
    back = [e for e in solid.edges() if e.bounding_box().max.Z < -BODY + 0.01]
    solid = fillet(back, SHOULDER)
    front = [e for e in solid.edges() if e.bounding_box().min.Z > -0.01]
    return chamfer(front, FRONT_EDGE)


def openings(pos, ref, grow=0.0):
    """A hole through the front wall over each key, the size of the cap
    that will sit in it plus GAP, and one over the status light. With
    grow, each is that much larger all round."""
    g = GAP + grow
    ring_xy = [pos[k] for k in ("Up", "Down", "Left", "Right")]
    cx = sum(p[0] for p in ring_xy) / 4
    cy = sum(p[1] for p in ring_xy) / 4
    up, dn = pos["Volup"], pos["Voldn"]
    sketches = [
        ((cx, cy), Circle(15.0 + g)),                 # d-pad ring and select
        (pos["Back"], Circle(5.0 + g)),
        (pos["Home"], RectangleRounded(10.0 + 2 * g, 10.0 + 2 * g, 3.0 + g)),
        (pos["Play"], Circle(5.5 + g)),
        (pos["Mute"], Circle(4.5 + g)),
        (((up[0] + dn[0]) / 2, (up[1] + dn[1]) / 2), RectangleRounded(9.0 + 2 * g, 20.0 + 2 * g, 4.4 + g)),
        (pos["Power"], Circle(3.5 + g)),
        (ref["D2"], Circle(1.0 + grow)),              # status light
    ]
    return [at(x, y, SPLIT - 1) * extrude(sketch, amount=-SPLIT + 2) for (x, y), sketch in sketches]


def key_shapes(pos):
    """Each key's centre and its outline as a function of how much it is
    grown all round. The d-pad ring and select share a centre."""
    ring_xy = [pos[k] for k in ("Up", "Down", "Left", "Right")]
    centre = (sum(p[0] for p in ring_xy) / 4, sum(p[1] for p in ring_xy) / 4)
    up, dn = pos["Volup"], pos["Voldn"]
    return {
        "ring": (centre, lambda g: Circle(15.0 + g)),
        "select": (centre, lambda g: Circle(SELECT_R + g)),
        "back": (pos["Back"], lambda g: Circle(5.0 + g)),
        "home": (pos["Home"], lambda g: RectangleRounded(10.0 + 2 * g, 10.0 + 2 * g, 3.0 + g)),
        "play": (pos["Play"], lambda g: Circle(5.5 + g)),
        "mute": (pos["Mute"], lambda g: Circle(4.5 + g)),
        "volume": (((up[0] + dn[0]) / 2, (up[1] + dn[1]) / 2),
                   lambda g: RectangleRounded(9.0 + 2 * g, 20.0 + 2 * g, 4.4 + g)),
        "power": (pos["Power"], lambda g: Circle(3.5 + g)),
    }


# The switches each cap presses, by the value the board gives them.
CAP_SWITCHES = {
    "ring": ("Up", "Down", "Left", "Right"), "select": ("Select",), "back": ("Back",),
    "home": ("Home",), "play": ("Play",), "mute": ("Mute",), "volume": ("Volup", "Voldn"),
    "power": ("Power",),
}


def cap(centre, outline, switches, seat, gap, top, hole=None):
    """One key cap, in the shell's coordinates and at rest.

    The body stands in an opening that is gap wider all round and whose
    lower edge is at height seat. Below the body a flange widens at 45
    degrees and rests against that edge, which keeps the cap in and
    centres it. A nub under the flange stops CAP_PLAY short of each
    switch's stem. With hole, the cap is a ring with a hole of that
    radius."""
    x, y = centre
    cone_top = seat + gap
    flange = cone_top - CAP_FLANGE
    body = at(x, y, cone_top) * extrude(outline(0.0), amount=top - cone_top)
    body += loft([at(x, y, flange) * outline(CAP_FLANGE), at(x, y, cone_top) * outline(0.0)])
    for sx, sy in switches:
        body += rod(sx, sy, STEM_TOP + CAP_PLAY, flange + 0.1, NUB)
    if hole is not None:
        body -= rod(x, y, flange - 1, top + 1, 2 * hole)
    return body


def caps(placement):
    """The key caps by name, at rest in the shell. Select stands in the
    d-pad ring and is kept in by it; the others are kept in by the front
    wall. Power's top is below the key face."""
    pos = by_value(placement)
    made = {}
    for name, (centre, outline) in key_shapes(pos).items():
        switches = [pos[k] for k in CAP_SWITCHES[name]]
        if name == "select":
            # Its opening is the ring's hole and its seat is the top of
            # the recess under the ring's inner edge.
            made[name] = cap(centre, outline, switches, RING_RECESS, SELECT_GAP, CAP_PROUD)
            continue
        top = POWER_TOP if name == "power" else CAP_PROUD
        hole = SELECT_R + SELECT_GAP if name == "ring" else None
        part = cap(centre, outline, switches, -FACE, GAP, top, hole)
        if name == "ring":
            x, y = centre
            part -= rod(x, y, STEM_TOP - 1, RING_RECESS, 2 * (SELECT_R + CAP_FLANGE + 0.3))
        made[name] = part
    return made


def rod(x, y, z0, z1, dia):
    return at(x, y, z0) * Cylinder(dia / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def front_part(shell, pos, ref):
    half = Box(200, 400, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    front = shell & (Pos(0, 0, SPLIT) * half)
    room = column(WALL) & (Pos(0, 0, -FACE) * slab(back=False)) & (Pos(0, 0, SPLIT - 1) * half)
    for x, y in BOARD_SCREWS + END_SCREWS:
        room -= rod(x, y, SPLIT, 0, BOSS)
    # Ribs across the room: they stiffen the front wall and rest on the
    # board's top face. One more runs from the top wall to the first
    # rib, left of the radio module, where no part stands. Each stops
    # 1.2 mm short of a key's opening.
    ribs = [box((0, WIDTH), (y - 0.6, y + 0.6), (SPLIT - 1, 0)) for y in FRONT_RIBS_Y]
    ribs.append(box((TOP_RIB_X - 0.6, TOP_RIB_X + 0.6), (0, FRONT_RIBS_Y[0]), (SPLIT - 1, 0)))
    clear = openings(pos, ref, grow=1.2)
    for rib in ribs:
        for hole in clear:
            rib -= hole
        room -= rib
    front -= room
    for hole in openings(pos, ref):
        front -= hole
    for x, y in BOARD_SCREWS + END_SCREWS:
        front -= rod(x, y, SPLIT - 1, SPLIT + THREAD + 0.5, SCREW_PILOT)
    return front


def back_part(shell):
    half = Box(200, 400, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    back = shell - (Pos(0, 0, SPLIT) * half)
    above_board_end = box((-5, WIDTH + 5), (-5, BOARD_END + BOARD_GAP), (-50, 50))
    # The board's pocket, then a shallower room under it. The step between
    # them carries the board.
    back -= column(2.0 - BOARD_GAP) & above_board_end & box((-5, 45), (-5, 160), (SPLIT - BOARD, SPLIT + 1))
    floor = SPLIT - BOARD - RIB
    under = column(2.0 + LEDGE) & above_board_end & box((-5, 45), (-5, 160), (floor, SPLIT))
    # Hollow down to a wall of BACK_WALL. The screw posts stand on that
    # wall and stop just under the board.
    # The hollow stops 3.5 mm short of the board's end: the door's groove
    # and the fingernail slots are cut into the solid behind it. The
    # battery wires' ends get a shallow room there.
    under += (column(4.0) & (Pos(0, 0, BACK_WALL) * slab(front=False))
              & box((-5, 45), (-5, BOARD_END - 3.5), (-50, floor + 0.2)))
    under += column(4.0) & box((-5, 45), (BOARD_END - 3.6, BOARD_END - 0.5), (floor - 1.5, floor + 0.2))
    # Each post is a beam from wall to wall, as wide as the post: its
    # first layer prints as one plain bridge.
    for x, y in BOARD_SCREWS:
        under -= box((0, WIDTH), (y - POST / 2, y + POST / 2), (-50, SPLIT - BOARD - POST_DROP))
    for y in BACK_RIBS_Y:
        under -= box((0, WIDTH), (y - 0.6, y + 0.6), (-50, SPLIT - BOARD - POST_DROP))
    back -= under
    # The beam's first layer stays whole over each screw hole, so the
    # bridge has no hole to print around. The screw pushes through it.
    skin = SPLIT - BOARD - POST_DROP - SKIN
    for x, y in BOARD_SCREWS:
        back -= rod(x, y, SCREW_SEAT, skin, SCREW_CLEAR)
    for x, y in END_SCREWS:
        back -= rod(x, y, SCREW_SEAT, SPLIT + 1, SCREW_CLEAR)
    for x, y in BOARD_SCREWS + END_SCREWS:
        back -= rod(x, y, -BATTERY - 1, SCREW_SEAT, SCREW_HEAD)

    # Battery bay, open to the front half and to the door. It runs from
    # the contacts' slot to the bridge's, under the back wall past the
    # door's end. The door's opening stops 0.3 mm short of the door's
    # end; a cell's positive end has to drop in there, in front of the
    # bridge's button.
    ledge = -BATTERY + DOOR
    mid = WIDTH / 2
    bay_x = (mid - BAY_W / 2, mid + BAY_W / 2)
    bay_y = (CONTACT_BACK + SLOT, BRIDGE_BACK - SLOT)
    back -= box(bay_x, (bay_y[0] + LIP[1], DOOR_Y[1] - 0.3), (ledge - 1, SPLIT + 1))
    back -= box(bay_x, (bay_y[0] + LIP[1], bay_y[1] - LIP[1]), (ledge, SPLIT + 1))
    # Two lips keep the bridge in its slot when the cells are out.
    back -= box((bay_x[0] + LIP[0], bay_x[1] - LIP[0]), (bay_y[1] - LIP[1] - 0.01, bay_y[1]), (ledge, SPLIT + 1))
    back -= box(DOOR_X, DOOR_Y, (-BATTERY - 1, ledge))
    for x0, x1 in door_tabs():
        back -= box((x0 - FIT, x1 + FIT), (DOOR_Y[1] - 1, DOOR_Y[1] + TAB_OUT + 0.2), (ledge - TAB - 0.1, ledge))
    # The plates slide into their slots from the split. Each contact's
    # outer edge sits behind the bay's side wall, and its tab lies in a
    # channel that runs on to the side wall. A rib is left between the two
    # contacts.
    back -= box((mid - BRIDGE_X / 2 - 0.2, mid + BRIDGE_X / 2 + 0.2), (bay_y[1], BRIDGE_BACK),
                (BRIDGE_Z[0] - SLACK, SPLIT + 1))
    slot_y = (CONTACT_BACK, bay_y[0])
    for side in (-1, 1):
        x = mid + side * CELL_PITCH / 2
        edges = sorted((x + side * CONTACT_X[0], x - side * CONTACT_X[1]))
        # A lip in front of each of the plate's two upright edges, wider
        # than the bridge's. The spring or the button stands in the
        # window between them. Behind the lips the slot is only GRIP
        # wide; it opens to SLOT for the first GRIP_LEAD from the split,
        # to start the plate.
        seat = CELL_Z - CONTACT_Z / 2 - SLACK
        back -= box((edges[0] - 0.1, edges[1] + 0.1), (CONTACT_BACK, CONTACT_BACK + GRIP), (seat, SPLIT + 1))
        back -= box((edges[0] - 0.1, edges[1] + 0.1), slot_y, (SPLIT - GRIP_LEAD, SPLIT + 1))
        window = sorted((x + side * (CONTACT_X[0] - POLE_LIP[0]), x - side * (CONTACT_X[1] - POLE_LIP[1])))
        back -= box(window, slot_y, (seat, SPLIT + 1))
        back -= box(window, (bay_y[0] - 0.01, bay_y[0] + LIP[1] + 0.01), (ledge, SPLIT + 1))
        tab = sorted((x + side * CONTACT_X[0], x + side * (CONTACT_X[0] + CONTACT_TAB[0] + 0.25)))
        back -= box(tab, slot_y, (CELL_Z - CONTACT_TAB[1] / 2 - 0.25, SPLIT + 1))
        # The wire leaves the tab through a gap in the wall and runs
        # under the board's end to its hole.
        wire = WIRE_X if side < 0 else (WIDTH - WIRE_X[1], WIDTH - WIRE_X[0])
        back -= box(wire, (BOARD_END - 0.6, CONTACT_BACK + 0.01), (floor - 1.5, SPLIT + 1))
    # The groove the door's snap sits in, and two slots for a fingernail
    # to get under the door's edge beside it.
    back -= at(mid - 4.5, DOOR_Y[0], ledge - NOSE) * Rot(0, 90, 0) * Cylinder(
        NOSE + 0.15, 9.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x0 in (mid - 10.5, mid + 5.5):
        back -= box((x0, x0 + 5.0), (DOOR_Y[0] - 2.5, DOOR_Y[0] + 1.0), (-BATTERY - 1, ledge + 0.5))
    return back


def door_tabs():
    mid = WIDTH / 2
    return [(mid - 8.0, mid - 3.0), (mid + 3.0, mid + 8.0)]


def door_part():
    ledge = -BATTERY + DOOR
    mid = WIDTH / 2
    top = DOOR_Y[0] + FIT
    # Only 0.1 mm of play at the tab end, so the snap cannot back out of
    # its groove.
    door = box((DOOR_X[0] + FIT, DOOR_X[1] - FIT), (top, DOOR_Y[1] - 0.1), (-BATTERY, ledge))
    for x0, x1 in door_tabs():
        door += box((x0, x1), (DOOR_Y[1] - 0.2, DOOR_Y[1] + TAB_OUT), (ledge - TAB, ledge))
    # A slot leaves a bar along the top edge that bends back as the snap
    # passes the shell's edge.
    door -= box((mid - 11.0, mid + 11.0), (top + SPRING, top + SPRING + 1.0), (-BATTERY - 1, ledge + 1))
    door += at(mid - 4.0, top + NOSE - NOSE_OUT, ledge - NOSE) * Rot(0, 90, 0) * Cylinder(
        NOSE, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return door


def build(placement):
    pos, ref = by_value(placement), by_ref(placement)
    shell = body()
    return front_part(shell, pos, ref), back_part(shell), door_part()


def on_bed(front, back, door):
    """The parts as they print, side by side: the front with its face on
    the bed, the back and the door with their outsides up."""
    front = Pos(WIDTH, 0, 0) * Rot(0, 180, 0) * front
    back = Pos(2 * WIDTH + 10, 0, SPLIT) * Rot(0, 180, 0) * back
    door = Pos(3 * WIDTH + 20, 0, -BATTERY + DOOR) * Rot(0, 180, 0) * door
    return front, back, door


def main():
    placement, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for name, part in zip(("front", "back", "door"), on_bed(*build(placement))):
        export_stl(part, str(out / f"mockup-{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
        export_step(part, str(out / f"mockup-{name}.step"))
        size = part.bounding_box()
        print(f"{name}: {size.size.X:.1f} x {size.size.Y:.1f} x {size.size.Z:.1f} mm, "
              f"{part.volume / 1000:.1f} cm3, {len(part.solids())} solid, bed face at z = {size.min.Z:.2f}")
    print(f"wrote {out}/mockup-front, -back and -door, as .step and .stl")
    # The caps as they print, tops on the bed, in one row. Select is a
    # file of its own: it prints in another colour.
    made = caps(placement)
    row, x = [], 0.0
    for name, part in made.items():
        flipped = Rot(0, 180, 0) * part
        size = flipped.bounding_box()
        flipped = Pos(x - size.min.X, -size.min.Y, -size.min.Z) * flipped
        x += size.size.X + 4.0
        export_step(flipped, str(out / f"cap-{name}.step"))
        export_stl(flipped, str(out / f"cap-{name}.stl"), tolerance=0.01, angular_tolerance=0.05)
        if name != "select":
            row.append(flipped)
    export_stl(Compound(children=row), str(out / "caps-keys.stl"), tolerance=0.01, angular_tolerance=0.05)
    print(f"wrote {out}/caps-keys.stl ({len(row)} caps) and cap-select.stl, tops on the bed")
    # The back half's contact end alone, to try the plates in their
    # slots without printing the whole back.
    _, back, _ = build(placement)
    end = back & box((-5, WIDTH + 5), (BOARD_END - 4.0, CONTACT_BACK + SLOT + 8.0), (-50, 50))
    export_stl(Pos(0, 0, SPLIT) * Rot(0, 180, 0) * end, str(out / "contact-test.stl"),
               tolerance=0.02, angular_tolerance=0.1)
    print(f"wrote {out}/contact-test.stl, {end.bounding_box().size.Y:.1f} mm of the back half around the contacts")


if __name__ == "__main__":
    main()
