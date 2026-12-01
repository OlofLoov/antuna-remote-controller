"""Build antuna-remote.kicad_pcb from the schematic: parts, positions, outline,
ground pours and the antenna keep-out. Routing is a separate step
(scripts/route-board.sh) because it rewrites tracks only.

Run with KiCad's Python, which has pcbnew:
  scripts/build-board.sh

Coordinates below are in millimetres on the shell's front face, as drawn in
openspec/changes/define-keys-and-layout/boards/front.svg: x from the left
edge, y down from the top edge. The board sits 2 mm inside the shell, room
for the shell's wall and a lap joint.
Every position lives in this file; the enclosure reads them back from the
placement export, never from here.
"""

import math
import os
import re
import subprocess
import sys
import tempfile
import uuid

import pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PROJECT = os.path.join(ROOT, "hardware/pcb/antuna-remote/antuna-remote")
LOCAL_LIB = os.path.join(ROOT, "hardware/pcb/lib/antuna.pretty")

KICAD_MODELS = "${KICAD10_3DMODEL_DIR}/"
MODELS = "${KIPRJMOD}/../lib/models/"

# Where the sheet sits on the KiCad page, so the board is not at the corner.
ORIGIN = (100.0, 50.0)

# Board edges in shell coordinates. The bottom edge stops short of the
# battery contacts, which sit in slots in the shell at y = 101.
LEFT, RIGHT, TOP, BOTTOM = 2.0, 38.0, 2.0, 100.0
CORNER_R = 9.0  # the shell's 11 mm corner, 2 mm in
# u-blox wants the NORA-B206 in the centre of a board edge, antenna end on
# the edge, with ground 10 mm to either side (system integration manual
# R03, section 3.2.4.1). The footprint's origin is on pad row F, 8.05 mm
# below the antenna edge and 6.25 mm above the other end; the module is
# 10.4 mm wide (data sheet R04, figure 5).
U1_X = 20.0
U1_Y = TOP + 8.05
MODULE_LEFT = U1_X - 5.2
MODULE_RIGHT = U1_X + 5.2
MODULE_BOTTOM = U1_Y + 6.25
MODULE_ROWS = "ABCDEFGHJK"


def u1(x, y):
    """A point given in the module's own millimetres, x right and y down
    from the footprint's origin."""
    return (round(U1_X + x, 4), round(U1_Y + y, 4))


def pad(name):
    """Centre of a module pad: 0.6 mm pads on a 1.1 mm grid, column 9 on
    the left, row A at the bottom, in the top view of figure 5. The pairs
    in columns 4 and 5 of rows E, F, G and J sit half a pitch in."""
    row, col = name[0], int(name[1])
    up = {"L": 5.9, "M": 7.4}.get(row)
    if up is None:
        up = (MODULE_ROWS.index(row) - 5) * 1.1
    x = (5 - col) * 1.1
    if col in (4, 5) and row in "EFGJ":
        x = 0.55 if col == 4 else -0.55
    return u1(x, -up)


# Keys by the net they pull low, centred under their caps in front.svg.
KEYS = {
    "KEY_POWER": (31.0, 11.0),
    "KEY_UP": (20.0, 25.0),
    "KEY_DOWN": (20.0, 47.0),
    "KEY_LEFT": (9.0, 36.0),
    "KEY_RIGHT": (31.0, 36.0),
    "KEY_SELECT": (20.0, 36.0),
    "KEY_BACK": (10.0, 60.0),
    "KEY_HOME": (30.0, 60.0),
    "KEY_PLAY": (20.0, 73.0),
    "KEY_MUTE": (11.0, 89.0),
    # The rocker's cap pivots at y = 89, midway between its two switches.
    "KEY_VOLUP": (27.5, 83.5),
    "KEY_VOLDN": (27.5, 94.5),
}

# Everything else by reference: (x, y, rotation in degrees, counter-clockwise).
PARTS = {
    "U1": (U1_X, U1_Y, 0),
    # Supply capacitor left of the module's bottom corner, on the track to
    # the VCC pads A7, A8 and B7.
    "C2": (13.6, U1_Y + 6.35, 180),
    # Crystal below the module's left half, by the XL1 and XL2 pads B6 and
    # C6, upright so the status light keeps the centre line.
    "Y1": (16.5, 18.6, 270),
    # Status light on the top face, centred, between the module and Up.
    "D2": (20.0, 18.6, 0),
    "R3": (26.6, 15.7, 270),
    # Programming pads below Power.
    "J1": (31.5, 20.3, 0),
    # Supply at the battery end: the two wire holes on the cells' axes.
    "BT1": (20.0, BOTTOM - 1.5, 0),
    "Q2": (20.0, 95.4, 0),
    "TP1": (16.0, 93.3, 0),
    "TP2": (16.0, 95.7, 0),
    # 10 uF across the supply, beside the battery wires.
    "C3": (11.5, 95.2, 0),
    # Serial log pads below their module pads (B4 and A3); the spare
    # pin's pad right of the module.
    "TP3": (24.9, 18.0, 0),
    "TP4": (22.6, 17.9, 0),
    "TP6": (35.6, 15.4, 0),
    # Debug light above Power.
    "D3": (32.6, 6.8, 180),
    "R4": (29.4, 6.8, 0),
    # A plated hole in the ground pours for a scope's ground wire.
    "TP7": (34.0, 75.0, 0),
}

# M2 screws through the board into the front shell's bosses. None near the
# antenna.
HOLES = [(35.0, 25.0), (5.0, 52.0), (35.0, 68.0), (5.0, 82.0)]
HOLE_CLEAR = 2.5  # mm from a hole's centre kept free of copper, for the boss

# u-blox's antenna keep-out (data sheet figure 5, manual figure 6): no
# copper on any layer in a T under the antenna, 8.2 mm wide from 4.7 to
# 7.1 mm above the origin and 6.0 mm wide from there to the board edge.
# The six ground pads L1, L9, M1, M2, M8 and M9 stand just outside it.
KEEPOUT_BOTTOM = U1_Y - 4.7
ANTENNA_KEEPOUT = [
    u1(-3.0, -8.55), u1(3.0, -8.55), u1(3.0, -7.1), u1(4.1, -7.1),
    u1(4.1, -4.7), u1(-4.1, -4.7), u1(-4.1, -7.1), u1(-3.0, -7.1),
]
# Ground only, on both layers, across the board level with the antenna:
# the ground u-blox asks for on either side of the module.
BESIDE_ANTENNA = (LEFT - 1.0, TOP - 1.0, RIGHT + 1.0, KEEPOUT_BOTTOM)
# On the bottom layer nothing but ground under the whole module.
UNDER_MODULE = (MODULE_LEFT - 0.5, KEEPOUT_BOTTOM, MODULE_RIGHT + 0.5, MODULE_BOTTOM + 0.3)
# The top layer under the module is drawn here; the router stays out.
MODULE_BODY = (MODULE_LEFT + 0.1, KEEPOUT_BOTTOM, MODULE_RIGHT - 0.1, MODULE_BOTTOM + 0.2)
# Solid ground under the crystal and its two tracks.
CRYSTAL = (15.3, MODULE_BOTTOM + 0.4, 18.3, 20.7)
# Tag-Connect's drawing keeps other copper 0.5 mm from its pads.
J1_PADS = (PARTS["J1"][0] - 2.2, PARTS["J1"][1] - 1.6, PARTS["J1"][0] + 2.2, PARTS["J1"][1] + 1.6)
# Where the router may not go though KiCad's own rules allow it.
ROUTER_KEEPOUTS = [CRYSTAL, J1_PADS, MODULE_BODY]
# FAN_AREA, a polygon, joins them further down.


def j1_pad(col, row):
    return (PARTS["J1"][0] + 1.27 * col, PARTS["J1"][1] + 0.635 * row)


def local(name):
    x, y = pad(name)
    return (round(x - U1_X, 4), round(y - U1_Y, 4))


# The twelve key pads on the module's left side, top to bottom.
LEFT_PADS = ["J9", "J8", "H9", "H8", "G9", "G8", "F9", "F8", "E9", "E8", "D8", "C8"]
FAN_X = 7.5      # where the fan ends in a via each and the router takes over
FAN_Y = 5.9      # the top track there
FAN_PITCH = 1.2  # room for those vias
FAN_START = -5.8


def out_left(name):
    """A pad in column 9 leaves straight to the left; one in column 8
    leaves through the 0.5 mm gap below its neighbour in column 9. That
    puts twelve tracks 0.55 mm apart, too close for a via: left to
    itself the router boxes some of them in. So each runs on at 45
    degrees until they are FAN_PITCH apart, and ends in a via."""
    x, y = local(name)
    if name[1] == "9":
        points = [u1(x, y)]
    else:
        y += 0.55
        points = [u1(x, y - 0.55), u1(x - 0.55, y)]
    start = u1(FAN_START, y)
    end_y = FAN_Y + FAN_PITCH * LEFT_PADS.index(name)
    drop = end_y - start[1]
    return points + [start, (round(start[0] - abs(drop), 4), end_y), (FAN_X, end_y)]


# The router stays out of the fan on both layers, so the bottom layer is
# solid ground there, beside the module. The lower edge runs along the
# last track.
FAN_END_Y = FAN_Y + FAN_PITCH * (len(LEFT_PADS) - 1)
FAN_AREA = [
    (FAN_X + 0.45, FAN_Y - 0.5), (MODULE_LEFT + 0.1, FAN_Y - 0.5),
    (MODULE_LEFT + 0.1, U1_Y + 3.85 + 0.4), (U1_X + FAN_START, U1_Y + 3.85 + 0.4),
    (U1_X + FAN_START - (FAN_END_Y - U1_Y - 3.85), FAN_END_Y + 0.4), (FAN_X + 0.45, FAN_END_Y + 0.4),
]


def out_right(name):
    x, y = local(name)
    if name[1] == "1":
        return [u1(x, y), u1(5.6, y)]
    return [u1(x, y), u1(x + 0.55, y + 0.55), u1(5.6, y + 0.55)]


def out_down(name, lane):
    """A pad in row B or C leaves between two pads of the rows below it,
    on the lane at x; a pad in row A leaves straight down."""
    x, y = local(name)
    if lane == x:
        return [u1(x, y), u1(x, 6.7)]
    return [u1(x, y), u1(lane, y + 0.55), u1(lane, 6.7)]


# The crystal's pads, 1.25 mm either side of its centre. The tracks end
# on the pad centres: the router only counts a track that does as
# connected, and gives up on the rest of the board when it cannot finish.
Y1_PADS = [(PARTS["Y1"][0], PARTS["Y1"][1] - 1.25), (PARTS["Y1"][0], PARTS["Y1"][1] + 1.25)]
SUPPLY_Y = U1_Y + 6.35
# The supply reaches C2 through a via below it, then the module.
SUPPLY_VIA = (PARTS["C2"][0] + 0.48, SUPPLY_Y + 1.0)
# The supply's other two ends get a via each in open board, so the router
# joins the three on the bottom layer. Left to itself it fenced one in.
J1_SUPPLY_VIA = (PARTS["J1"][0] - 3.3, J1_PADS[3] + 1.0)
BATTERY_SUPPLY_VIA = (PARTS["TP1"][0], PARTS["TP1"][1] - 1.4)
C2_GROUND_VIA = (PARTS["C2"][0] - 1.0, SUPPLY_Y + 0.9)

# Tracks drawn here, not by the router: (net, width, points), top layer.
# The module's pads are a grid with 0.5 mm between them, so every pad
# inside the outer ring is brought out here, one track to a gap. The
# crystal's and the supply's want to be short and direct, and the
# programming pads' want to leave straight out.
PREROUTES = [
    ("/KEY_VOLDN", 0.15, out_left("J9")),
    ("/KEY_MUTE", 0.15, out_left("J8")),
    ("/KEY_VOLUP", 0.15, out_left("H9")),
    ("/KEY_PLAY", 0.15, out_left("H8")),
    ("/KEY_HOME", 0.15, out_left("G9")),
    ("/KEY_BACK", 0.15, out_left("G8")),
    ("/KEY_DOWN", 0.15, out_left("F9")),
    ("/KEY_RIGHT", 0.15, out_left("F8")),
    ("/KEY_LEFT", 0.15, out_left("E9")),
    ("/KEY_SELECT", 0.15, out_left("E8")),
    ("/KEY_UP", 0.15, out_left("D8")),
    ("/KEY_POWER", 0.15, out_left("C8")),
    ("/RESET", 0.15, [pad("J3"), u1(2.75, -3.85), u1(5.6, -3.85)]),
    ("/SWDCLK", 0.15, out_right("J2")),
    ("/SWDIO", 0.15, out_right("H2")),
    ("/DEBUG_LED", 0.15, out_right("E1")),
    ("/SPARE_P2_04", 0.15, out_right("E2")),
    ("/STATUS_LED", 0.15, out_right("C1")),
    ("/LOG_TX", 0.15, out_down("B4", 0.55)),
    ("/SWO", 0.15, out_down("C4", 1.65)),
    ("/LOG_RX", 0.15, out_down("A3", 2.2) + [PARTS["TP4"][:2]]),
    # The crystal: XL2 from C6 to its upper pad, XL1 from B6 round to the
    # lower one, 4 and 7 mm long.
    ("/XL2", 0.15, [pad("C6"), u1(-1.65, 3.85), (18.35, Y1_PADS[0][1] - 0.35), (18.0, Y1_PADS[0][1]),
                    Y1_PADS[0]]),
    ("/XL1", 0.15, [pad("B6"), u1(-0.55, 4.95), (19.45, Y1_PADS[1][1] - 3.05),
                    (17.85, Y1_PADS[1][1] - 1.45), (17.85, Y1_PADS[1][1]), Y1_PADS[1]]),
    # The supply: C2, then pads A8, A7 and B7.
    ("/VBAT", 0.3, [SUPPLY_VIA, (SUPPLY_VIA[0], SUPPLY_Y), (pad("A8")[0], SUPPLY_Y), pad("A8"),
                    pad("A7"), pad("B7")]),
    ("/GND", 0.3, [(PARTS["C2"][0] - 0.48, SUPPLY_Y), C2_GROUND_VIA]),
    # The module's ground pads, each to a via or to a neighbour with one.
    # The six beside the antenna sit in the top pour, with a via each side.
    ("/GND", 0.2, [pad("B8"), pad("A9"), u1(-5.5, 5.5)]),
    ("/GND", 0.2, [pad("B2"), pad("A1"), u1(5.5, 5.5)]),
    ("/GND", 0.2, [pad("F5"), pad("E5"), u1(-0.55, 2.2)]),
    ("/GND", 0.2, [pad("F4"), pad("E4"), u1(0.55, 2.2)]),
    ("/GND", 0.15, [pad("K5"), u1(0, -2.2)]),
    ("/GND", 0.2, [pad("K8"), pad("K7"), u1(-1.375, -3.575), u1(-1.375, -2.2)]),
    ("/GND", 0.2, [pad("K2"), pad("K3"), u1(1.375, -3.575), u1(1.375, -2.2)]),
    ("/SWDIO", 0.2, [j1_pad(-1, -1), (j1_pad(-1, -1)[0], J1_PADS[1] - 0.6)]),
    ("/SWDCLK", 0.2, [j1_pad(0, -1), (j1_pad(0, -1)[0], J1_PADS[1] - 0.6)]),
    ("/SWO", 0.2, [j1_pad(1, -1), (j1_pad(1, -1)[0], J1_PADS[1] - 0.6)]),
    ("/VBAT", 0.2, [j1_pad(-1, 1), (j1_pad(-1, 1)[0], J1_PADS[3] + 1.0), J1_SUPPLY_VIA]),
    ("/VBAT", 0.3, [PARTS["TP1"][:2], BATTERY_SUPPLY_VIA]),
    ("/RESET", 0.2, [j1_pad(0, 1), (j1_pad(0, 1)[0], J1_PADS[3] + 0.6)]),
    ("/GND", 0.2, [j1_pad(1, 1), (j1_pad(1, 1)[0], J1_PADS[3] + 1.0)]),
]
# Vias at the ends of the tracks above.
LEFT_KEYS = [(net, points[-1]) for net, _, points in PREROUTES[:len(LEFT_PADS)]]
VIAS = [("/VBAT", SUPPLY_VIA), ("/VBAT", J1_SUPPLY_VIA), ("/VBAT", BATTERY_SUPPLY_VIA)] + LEFT_KEYS
GROUND_VIAS = [
    (j1_pad(1, 1)[0], J1_PADS[3] + 1.0), C2_GROUND_VIA,
    u1(-5.5, 5.5), u1(5.5, 5.5), u1(-0.55, 2.2), u1(0.55, 2.2), u1(0, -2.2),
    u1(-1.375, -2.2), u1(1.375, -2.2), u1(-5.7, -7.3), u1(5.7, -7.3), u1(-5.7, -5.9), u1(5.7, -5.9),
    # Two more through the open row D, so the ground under the module has
    # a via every 1.5 mm or so.
    u1(-1.375, 2.2), u1(1.375, 2.2),
]


def mm(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN[0] + x), pcbnew.FromMM(ORIGIN[1] + y))


def kicad_cli():
    mac = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
    return mac if os.path.exists(mac) else "kicad-cli"


def footprint_dir(lib):
    if lib == "antuna":
        return LOCAL_LIB
    for env in ("KICAD10_FOOTPRINT_DIR", "KICAD9_FOOTPRINT_DIR"):
        if os.environ.get(env):
            return os.path.join(os.environ[env], lib + ".pretty")
    for base in ("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints",
                 "/usr/share/kicad/footprints"):
        if os.path.isdir(base):
            return os.path.join(base, lib + ".pretty")
    sys.exit("KiCad footprint libraries not found")


def parse_sexpr(text):
    tokens = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    pos = 0

    def item():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        if tok == "(":
            out = []
            while tokens[pos] != ")":
                out.append(item())
            pos += 1
            return out
        return tok[1:-1].replace('\\"', '"') if tok.startswith('"') else tok

    return item()


def children(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def value_of(node, key):
    found = children(node, key)
    return found[0][1] if found and len(found[0]) > 1 else ""


def read_netlist():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "antuna.net")
        subprocess.run([kicad_cli(), "sch", "export", "netlist", "-o", path, PROJECT + ".kicad_sch"],
                       check=True, capture_output=True)
        tree = parse_sexpr(open(path).read())
    parts = []
    for comp in children(children(tree, "components")[0], "comp"):
        props = {value_of(p, "name"): value_of(p, "value") for p in children(comp, "property")}
        fields = {}
        for f in children(children(comp, "fields")[0], "field") if children(comp, "fields") else []:
            name = value_of(f, "name")
            fields[name] = f[2] if len(f) > 2 and not isinstance(f[2], list) else ""
        parts.append({
            "ref": value_of(comp, "ref"),
            "value": value_of(comp, "value"),
            "footprint": value_of(comp, "footprint"),
            "uuid": value_of(comp, "tstamps"),
            "fields": fields,
            "props": props,
        })
    nets = {}
    for net in children(children(tree, "nets")[0], "net"):
        name = value_of(net, "name")
        for node in children(net, "node"):
            nets[(value_of(node, "ref"), value_of(node, "pin"))] = name
    return parts, nets


def add_line(board, a, b):
    seg = pcbnew.PCB_SHAPE(board)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetStart(mm(*a))
    seg.SetEnd(mm(*b))
    seg.SetLayer(pcbnew.Edge_Cuts)
    seg.SetWidth(pcbnew.FromMM(0.1))
    board.Add(seg)


def add_arc(board, centre, start_deg, end_deg):
    # Angles on screen, y down, so 270 points up.
    def at(deg):
        return (centre[0] + CORNER_R * math.cos(math.radians(deg)),
                centre[1] + CORNER_R * math.sin(math.radians(deg)))
    arc = pcbnew.PCB_SHAPE(board)
    arc.SetShape(pcbnew.SHAPE_T_ARC)
    arc.SetArcGeometry(mm(*at(start_deg)), mm(*at((start_deg + end_deg) / 2)), mm(*at(end_deg)))
    arc.SetLayer(pcbnew.Edge_Cuts)
    arc.SetWidth(pcbnew.FromMM(0.1))
    board.Add(arc)
    return at(start_deg), at(end_deg)


def perimeter(inset):
    """The board outline as points, moved inset mm inwards."""
    r = CORNER_R - inset
    left_c = (LEFT + CORNER_R, TOP + CORNER_R)
    right_c = (RIGHT - CORNER_R, TOP + CORNER_R)
    pts = []
    for centre, start in ((left_c, 180), (right_c, 270)):
        for k in range(13):
            a = math.radians(start + 90 * k / 12)
            pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)))
    pts += [(RIGHT - inset, BOTTOM - inset), (LEFT + inset, BOTTOM - inset)]
    return pts


def outline(board):
    left_c = (LEFT + CORNER_R, TOP + CORNER_R)
    right_c = (RIGHT - CORNER_R, TOP + CORNER_R)
    add_arc(board, left_c, 180, 270)
    add_line(board, (left_c[0], TOP), (right_c[0], TOP))
    add_arc(board, right_c, 270, 360)
    add_line(board, (RIGHT, right_c[1]), (RIGHT, BOTTOM))
    add_line(board, (RIGHT, BOTTOM), (LEFT, BOTTOM))
    add_line(board, (LEFT, BOTTOM), (LEFT, left_c[1]))


def polygon(zone, corners):
    outline_poly = zone.Outline()
    outline_poly.NewOutline()
    for c in corners:
        outline_poly.Append(mm(*c))


def ground_and_keepout(board):
    gnd = board.FindNet("/GND")
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer)
        zone.SetNet(gnd)
        zone.SetLocalClearance(pcbnew.FromMM(0.25))
        zone.SetMinThickness(pcbnew.FromMM(0.2))
        # Solid to the module's fine-pitch pads and the switches, spokes
        # to the through-hole LED; place() sets spokes for small passives.
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        zone.SetThermalReliefGap(pcbnew.FromMM(0.25))
        zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.3))
        polygon(zone, [(0, 0), (40, 0), (40, 105), (0, 105)])
        board.Add(zone)
    # A 0.4 mm ring inside the outline with no tracks or vias, so the
    # autorouter keeps the fab's copper-to-edge clearance; it reads rule
    # areas but not KiCad's edge clearance.
    ring = pcbnew.ZONE(board)
    ring.SetIsRuleArea(True)
    ring.SetLayerSet(pcbnew.LSET.AllCuMask())
    ring.SetDoNotAllowTracks(True)
    ring.SetDoNotAllowVias(True)
    ring.SetDoNotAllowZoneFills(False)
    ring.SetDoNotAllowPads(False)
    ring.SetDoNotAllowFootprints(False)
    ring.SetZoneName("edge clearance for the router")
    poly = ring.Outline()
    poly.NewOutline()
    for p in perimeter(-0.05):
        poly.Append(mm(*p))
    poly.NewHole()
    for p in perimeter(0.4):
        poly.Append(mm(*p), 0, 0)
    board.Add(ring)

    rule_area(board, "antenna keep-out", ANTENNA_KEEPOUT, fill=False, tracks=False, vias=False)
    # Vias stay allowed in the next two so ground vias can go in; the
    # project's .kicad_dru keeps signal vias out.
    rule_area(board, "ground beside the antenna", corners(BESIDE_ANTENNA), tracks=False)
    rule_area(board, "under the module", corners(UNDER_MODULE), tracks=False, layers=[pcbnew.B_Cu])
    rule_area(board, "under the crystal", corners(CRYSTAL), tracks=False, layers=[pcbnew.B_Cu])
    for n, (x, y) in enumerate(HOLES):
        ring = [(x + HOLE_CLEAR * math.cos(math.radians(a)), y + HOLE_CLEAR * math.sin(math.radians(a)))
                for a in range(0, 360, 15)]
        rule_area(board, f"screw boss {n + 1}", ring, fill=False, tracks=False, vias=False)


def corners(box):
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rule_area(board, name, corners, fill=True, tracks=True, vias=True, layers=None):
    rule = pcbnew.ZONE(board)
    rule.SetIsRuleArea(True)
    if layers:
        lset = pcbnew.LSET()
        for layer in layers:
            lset.AddLayer(layer)
        rule.SetLayerSet(lset)
    else:
        rule.SetLayerSet(pcbnew.LSET.AllCuMask())
    rule.SetDoNotAllowZoneFills(not fill)
    rule.SetDoNotAllowTracks(not tracks)
    rule.SetDoNotAllowVias(not vias)
    rule.SetDoNotAllowPads(False)
    rule.SetDoNotAllowFootprints(False)
    rule.SetZoneName(name)
    polygon(rule, corners)
    board.Add(rule)


def inside(box, at, margin=0.0):
    x0, y0, x1, y1 = box
    lo, hi = mm(x0 - margin, y0 - margin), mm(x1 + margin, y1 + margin)
    return lo.x <= at.x <= hi.x and lo.y <= at.y <= hi.y


def no_via(at, margin=0.4):
    """Where no via may go: under the antenna, by the crystal, between the
    programming pads and where a screw boss lands."""
    keepout = (U1_X - 4.1, TOP - 1.0, U1_X + 4.1, KEEPOUT_BOTTOM)
    if any(inside(box, at, margin) for box in (keepout, CRYSTAL, J1_PADS)):
        return True
    reach = pcbnew.FromMM(HOLE_CLEAR + margin)
    return any((mm(*hole) - at).EuclideanNorm() < reach for hole in HOLES)


def place(board, parts, nets):
    netinfo = {}
    for name in sorted(set(nets.values())):
        item = pcbnew.NETINFO_ITEM(board, name)
        board.Add(item)
        netinfo[name] = item
    key_of = {}
    for (ref, _pin), name in nets.items():
        if name.lstrip("/") in KEYS and ref.startswith("SW"):
            key_of[ref] = name.lstrip("/")
    missing = []
    for part in parts:
        ref = part["ref"]
        lib, name = part["footprint"].split(":", 1)
        fp = pcbnew.FootprintLoad(footprint_dir(lib), name)
        if fp is None:
            sys.exit(f"{ref}: footprint {part['footprint']} not found")
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(part["value"])
        for field, text in part["fields"].items():
            if field not in ("Reference", "Value", "Footprint") and text:
                fp.SetField(field, text)
                fp.GetField(field).SetVisible(False)
        # The board is too dense for reference text on the silkscreen; the
        # assembly drawing (F.Fab) and the placement file carry them.
        fp.Reference().SetVisible(False)
        fp.SetPath(pcbnew.KIID_PATH("/" + part["uuid"]))
        if "dnp" in part["props"]:
            fp.SetDNP(True)
        if "exclude_from_bom" in part["props"]:
            fp.SetExcludedFromBOM(True)
            fp.SetExcludedFromPosFiles(True)
        # 3D bodies come from hardware/pcb/lib/models, committed, so a
        # render needs no KiCad 3D library and no download.
        # Models() yields copies when iterated; index it to change the path.
        for k in range(len(fp.Models())):
            model = fp.Models()[k]
            if model.m_Filename.startswith(KICAD_MODELS):
                model.m_Filename = MODELS + "kicad/" + model.m_Filename[len(KICAD_MODELS):]
        if name == "SW_Push_1P1T_XKB_TS-1187A":
            # KiCad ships no body for this switch; make_models.py draws one.
            fp.Models()[0].m_Filename = MODELS + "XKB_TS-1187A.wrl"
        for model in fp.Models():
            if not model.m_Filename.startswith(MODELS):
                sys.exit(f"{ref}: 3D model {model.m_Filename} is not in hardware/pcb/lib/models")
        if ref == "BT1":
            fp.SetExcludedFromPosFiles(True)  # wires, soldered at home
        if ref[0] in "RCL" or ref in ("D2", "D3"):
            # Small parts meet the pours through thermal spokes, so both
            # ends heat alike in reflow and the part does not stand up.
            for pad in fp.Pads():
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        if ref in key_of:
            x, y = KEYS[key_of[ref]]
            rot = 0
        elif ref in PARTS:
            x, y, rot = PARTS[ref]
        else:
            missing.append(ref)
            continue
        board.Add(fp)
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            net = nets.get((ref, pad.GetNumber()))
            if net:
                pad.SetNet(netinfo[net])
    if missing:
        sys.exit("no position for " + ", ".join(missing))
    for n, (x, y) in enumerate(HOLES):
        fp = pcbnew.FootprintLoad(footprint_dir("MountingHole"), "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetReference(f"H{n + 1}")
        fp.Reference().SetVisible(False)
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY
                         | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        board.Add(fp)
        fp.SetPosition(mm(x, y))


# Bottom silkscreen: the board's name and revision, and the text JLCPCB
# replaces with its order number, so they do not put it among the keys.
MARKS = [("ANTUNA REMOTE REV A", (18.0, 40.0)), ("JLCJLCJLCJLC", (18.0, 43.0))]


def marks(board):
    for words, at in MARKS:
        text = pcbnew.PCB_TEXT(board)
        text.SetText(words)
        text.SetLayer(pcbnew.B_SilkS)
        text.SetPosition(mm(*at))
        text.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        text.SetTextThickness(pcbnew.FromMM(0.15))
        text.SetMirrored(True)
        board.Add(text)


def add_track(board, net, a, b, width):
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(a)
    track.SetEnd(b)
    track.SetWidth(pcbnew.FromMM(width))
    track.SetLayer(pcbnew.F_Cu)
    track.SetNet(net)
    track.SetLocked(True)
    board.Add(track)
    return track


def add_via(board, at, net="/GND"):
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(at)
    via.SetWidth(pcbnew.FromMM(0.6))
    via.SetDrill(pcbnew.FromMM(0.3))
    via.SetNet(board.FindNet(net))
    via.SetLocked(True)
    board.Add(via)
    return via


def preroute(board):
    tracks = []
    for net, width, points in PREROUTES:
        for a, b in zip(points, points[1:]):
            tracks.append(add_track(board, board.FindNet(net), mm(*a), mm(*b), width))
    for at in GROUND_VIAS:
        add_via(board, mm(*at))
    for net, at in VIAS:
        tracks.append(add_via(board, mm(*at), net))
    return tracks


def ground_vias(board, drawn):
    """Give every ground pad a via of its own, on a short track, before
    routing. The router then routes around them, so no ground pad can end
    up boxed in on a sliver of pour, and each pad has a short path to the
    bottom pour. The module's own ground pads are drawn in PREROUTES."""
    gnd = board.FindNet("/GND")
    edge = []
    for p in perimeter(1.0):
        edge.append(p)
    outline = pcbnew.SHAPE_LINE_CHAIN()
    for p in edge:
        outline.Append(mm(*p))
    outline.SetClosed(True)
    pads = [pad for fp in board.GetFootprints() for pad in fp.Pads()]
    yards = {fp.GetReference(): fp.GetCourtyard(pcbnew.F_CrtYd) for fp in board.GetFootprints()}
    placed = []
    radius = pcbnew.FromMM(0.3)

    def free(start, at, own):
        if not outline.PointInside(at):
            return False
        if no_via(at) or inside(MODULE_BODY, at, 0.4):
            return False
        for ref, yard in yards.items():
            if ref != own and yard.OutlineCount() and yard.Contains(at):
                return False
        circle = pcbnew.SHAPE_CIRCLE(at, radius)
        for pad in pads:
            if pad.GetNetname() == "/GND" and pad.GetParentFootprint().GetReference() == own:
                gap = 0.15
            else:
                gap = 0.35
            if pad.GetEffectiveShape(pcbnew.F_Cu).Collide(circle, pcbnew.FromMM(gap)):
                return False
        for other in placed:
            if (other - at).EuclideanNorm() < pcbnew.FromMM(1.1):
                return False
        # The via and its short track must clear other nets' pads and the
        # tracks drawn above.
        path = pcbnew.SHAPE_SEGMENT(start, at, pcbnew.FromMM(0.3))
        for pad in pads:
            if pad.GetNetname() != "/GND" and pad.GetEffectiveShape(pcbnew.F_Cu).Collide(path, pcbnew.FromMM(0.2)):
                return False
        for track in drawn:
            if track.GetNetname() == "/GND":
                continue
            shape = track.GetEffectiveShape(pcbnew.F_Cu)
            if shape.Collide(path, pcbnew.FromMM(0.2)) or shape.Collide(circle, pcbnew.FromMM(0.25)):
                return False
        return True

    for pad in pads:
        if pad.GetNetname() != "/GND" or pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        own = pad.GetParentFootprint().GetReference()
        centre = pad.GetPosition()
        if own in ("J1", "C2", "U1"):
            continue  # drawn above
        spot = None
        for dist in (0.9, 1.2, 1.5, 1.8, 2.2, 2.6):
            for step in range(16):
                a = math.radians(step * 22.5 + 90)
                at = pcbnew.VECTOR2I(centre.x + int(pcbnew.FromMM(dist) * math.cos(a)),
                                     centre.y + int(pcbnew.FromMM(dist) * math.sin(a)))
                if free(centre, at, own):
                    spot = at
                    break
            if spot:
                break
        if spot is None:
            print(f"no room for a ground via at {own} pad {pad.GetNumber()}")
            continue
        placed.append(spot)
        add_via(board, spot)
        add_track(board, gnd, centre, spot, 0.3)


def stable_uuids(board):
    """Name every item by what it is and where, not at random, so a rebuild
    of the same inputs writes the same file and the diff shows only what
    changed. KiCad orders items by these ids when it saves."""
    seen = set()
    ns = uuid.UUID("8c5e1c34-55a3-4d52-9a0e-6c2f7e1b4d90")
    named = []

    def put(item, key):
        k, n = key, 0
        while k in seen:
            n += 1
            k = f"{key}#{n}"
        seen.add(k)
        named.append((item, str(uuid.uuid5(ns, k))))

    def where(p):
        return f"{p.x},{p.y}"

    def shape(item):
        box = item.GetBoundingBox()
        return f"{item.GetClass()}/{item.GetLayer()}/{where(box.GetOrigin())}/{where(box.GetEnd())}"

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        put(fp, "fp/" + ref)
        for pad in fp.Pads():
            put(pad, f"fp/{ref}/pad/{pad.GetNumber()}")
        for field in fp.GetFields():
            put(field, f"fp/{ref}/field/{field.GetName()}")
        for item in fp.GraphicalItems():
            put(item, f"fp/{ref}/{shape(item)}")
        for i, zone in enumerate(fp.Zones()):
            put(zone, f"fp/{ref}/zone/{i}")
    for item in board.GetDrawings():
        put(item, "drawing/" + shape(item))
    for track in board.GetTracks():
        if track.GetClass() == "PCB_VIA":
            put(track, f"via/{where(track.GetPosition())}")
        else:
            put(track, f"track/{track.GetLayer()}/{where(track.GetStart())}/{where(track.GetEnd())}")
    for i in range(board.GetAreaCount()):
        zone = board.GetArea(i)
        box = zone.Outline().BBox()
        put(zone, f"zone/{zone.GetZoneName()}/{zone.GetLayerSet().FmtHex()}/{zone.GetNetname()}/"
                  f"{where(box.GetOrigin())}/{where(box.GetEnd())}")
    # Two passes, so no item takes an id another still holds.
    for item, _ in named:
        item.SetUuid(pcbnew.KIID())
    for item, new in named:
        item.SetUuid(pcbnew.KIID(new))


POINT = re.compile(r'(\(point\s+\(at ([-\d.]+) ([-\d.]+)\)\s+\(size [-\d.]+\)\s+'
                   r'\(layer "([^"]+)"\)\s+\(uuid ")[0-9a-f-]+"')


def save(board, path):
    stable_uuids(board)
    pcbnew.SaveBoard(path, board)
    # pcbnew's Python has no wrapper for footprint points, so their ids
    # are set in the file.
    ns = uuid.UUID("8c5e1c34-55a3-4d52-9a0e-6c2f7e1b4d90")
    text = open(path).read()
    text = POINT.sub(lambda m: f'{m.group(1)}{uuid.uuid5(ns, "point/" + "/".join(m.groups()[1:]))}"', text)
    open(path, "w").write(text)


def main():
    parts, nets = read_netlist()
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
    outline(board)
    place(board, parts, nets)
    marks(board)
    ground_and_keepout(board)
    ground_vias(board, preroute(board))
    # The placement export reads from here: shell coordinates, x right, y down.
    board.GetDesignSettings().SetAuxOrigin(mm(0, 0))
    board.GetDesignSettings().SetGridOrigin(mm(0, 0))
    path = PROJECT + ".kicad_pcb"
    save(board, path)
    # Reload with the project so its net classes apply, then fill the pours.
    board = pcbnew.LoadBoard(path)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    save(board, path)
    print(f"wrote {os.path.relpath(path, ROOT)}: {len(parts)} parts")


if __name__ == "__main__":
    main()
