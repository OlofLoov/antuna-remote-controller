## Context

Target: no board revision yet. These decisions feed PCB rev A and
enclosure rev A. The board in `boards/front.svg` is the intent; once the
PCB exists, its placement export is the one source for key positions.

## Decisions

### 1. Layout, top to bottom

Drawn in `boards/front.svg`, 40 by 154 mm:

- Top edge: closed (decision 12). Top face: status light at center, Power
  at upper right, inside a raised ring.
- D-pad, 30 mm across, one ring that tilts onto four switches, with select
  in the middle, 13 mm across with a 0.4 mm gap to the ring, centered
  36 mm from the top.
- Back (round) at left and Home (rounded square) at right, 60 mm from the
  top, 20 mm apart.
- Play/pause, 11 mm across, centered 73 mm from the top.
- Mute (round) at left and a volume rocker, 9 by 20 mm, at right, both
  centered 89 mm from the top. The rocker pivots at its middle, 5.5 mm
  from each of its two switches, so up and down take the same force.
- From 101 mm down: the battery bay, past the end of the PCB, no keys.

Options considered: volume on the side edge (easy to press by accident
when gripping, harder to print), and play/pause inside the d-pad ring
(fewer keys to find but a crowded center). Both rejected.

### 2. Profile: a flat front, a back that swells into the palm

Inside the limits of 11 mm over the keys and 14 mm at the battery end.
The owner found 20 mm too chunky on 2026-11-25, and the first printed
mock-up, a 6 mm slab with a step up to the cells, uncomfortable on
2026-11-28 (`docs/bench/2026-11-28-grip-mockup-1.md`). They named a
Samsung-style TV remote as the grip to aim for: a rounded back that grows
thicker toward the hand, with no steps.

- Over the keys, 9 mm of body and 10.5 mm with the caps. From the front:
  1.2 mm front wall, 2.5 mm of room for the parts, 1.6 mm PCB with
  every part on the top side, 0.5 mm of ribs under it, then 3.2 mm of
  back, hollowed to a 2 mm wall. The room was 2.0 mm until the second
  print (2026-11-30): the radio module then planned was up to 2.05 mm
  tall, and the printed front was not flat. The module since chosen is
  1.9 mm, give or take 0.1. That depth lets the back's edges be
  rounded 6 mm. The board is 1.6 mm because that is JLCPCB's default;
  the first plan had 1.0 mm.
- The back swells from 9 mm at 64 mm from the top to 14 mm at 96 mm, in
  one curve under the lower keys, and stays 14 mm to the end: a 10.5 mm
  cell, the 1.2 mm front wall, a 1.6 mm door and 0.7 mm of clearance.
  The key face stays flat to the end.
- The back's edges are rounded 6 mm all the way round. The front's
  have a 1.2 mm chamfer, since the front prints with its face on the
  bed and a rounded edge would start as an overhang.
- The front is flat from end to end. Until 2026-11-29 the top 16 mm
  rose 4.2 mm, a head over an IR LED that lay on the board. The LED
  went with infrared (`design-pcb-rev-a` decision 2) and the head with
  it.
- Power's cap ends below the key face, in its opening. The second
  print had a ring around Power, 1.5 mm high. A ring stands in the way
  of printing the front face down, so it is left out; whether a cap
  under the face is enough is tried with the caps.

Options considered for the back: a back curved across its whole width,
like the remote the owner named (the CAD kernel could not round its ends,
and the door would be curved, which prints badly), and keeping the slab
with larger corner radii (still a step under the palm). Both rejected.
The flat back with 6 mm edges is the first to print; a fuller curve is
the next thing to try if it is still not comfortable.

Options considered for Power: a cap flush with the key face (a hand
gripping the top end presses it). Rejected.

### 3. Batteries past the PCB's end, contacts held by the shell

An AAA cell is 10.5 mm across, so any cell under the PCB sets the
thickness at about 18 mm or more. The cells instead lie side by side past
the end of the PCB, on 11.5 mm centers.

Length, from Keystone's catalog page 42: contacts 5204 and 5226 at one end
and the bridge 5213 at the other need 49.5 mm between their plates for an
AAA cell. From the board's end at 100 mm: 0.3 mm of play, a 0.9 mm wall
behind the contacts, the plates' 0.5 mm each and the 49.5 mm between
them, which leaves a 2.3 mm end wall in the 154 mm shell. The first draft
had 46 mm in a 150 mm shell, shorter than the cells need.

The contact plates stand across the cells, at right angles to the PCB, so
they cannot lie on pads. Each plate slides into a slot in the back half
from the split, before the front goes on, and the slot takes the springs'
push and a drop's knock. The slots are 1.0 mm wide for 0.5 mm plates:
the plates have barbs, and a printed slot comes out narrow. The battery
door carries no contact, so a drop on the end does not load it.

Each plate has a lip, 1.0 by 0.6 mm, in front of both its upright edges,
and its spring or button stands in the window between them. The first
print with slots had lips only at the bridge. The owner fitted the
contacts on 2026-12-10: the bridge stayed in its slot, the spring and the
button did not. Each of those two was held by 0.55 mm of the bay's side
wall along its outer edge and by nothing along its inner edge. The two
inner lips are one post, 3.7 mm wide, between the cells' ends.
With the lips the two pole plates stayed in but still moved (the owner,
2026-12-11), and the owner asked for wider lips. A 1.0 mm lip holds
only the plate's very edge. The pole plates' lips are now 2.2 mm over
the tab edge and 1.6 mm over the far edge, which stops each 0.7 mm
short of the spring: 5.2 mm across, scaled from the catalog's drawing.
The two inner lips make one post 4.9 mm wide. Behind the lips the slot
is 0.8 mm, and 1.0 mm for the first millimetre from the split to start
the plate. The bridge's slot and lips are unchanged.
`build-mockup.sh` also writes `contact-test.stl`, 14 mm of the back half
around these slots, to try a change there without printing the whole
back.

Read against the drawings on catalog page 17, neither kind of plate fits
a 14 mm body the way it is drawn:

- The spring (5204) and the button (5226) are 17 mm from the plate's top
  to the tab's end, and the cells leave 11.2 mm between the door and the
  front wall. They lie on their sides, tabs pointing out to the side
  walls, each tab in a channel. The button is on the left, where the
  board has BAT+, and the spring on the right.
- The bridge is 11 mm tall with its contacts 3.5 mm from one edge, so
  centred on the cells it reaches through the front wall or the back.
  Its two 1.5 mm legs are cut off, which leaves 9.5 mm, and it stands
  with that edge to the front, 0.3 mm towards the back. With the 5213 in
  that position its spring is on the left and its button on the right,
  which is what the contacts at the other end need. Turned the other
  way it would stand outside the rounded bottom end, and the 5214 is
  its mirror image, so with it the two wires would have to cross. Two lips, 1.0 by
  0.6 mm, keep it in its slot when the cells are out.

A wire from each tab passes a 2 mm gap in the wall behind the contacts,
runs under the board's end and comes up through its hole in the PCB,
14.25 and 25.75 mm from the left edge.

A cell goes in negative end first, against its spring, and its positive
end then drops in front of the button. So the door's opening has to
reach the positive end at both ends of the bay. At the bottom end that
is 2.3 mm short of the bridge, and the door now ends at 149.2 mm, where
the back has only begun to curve (0.12 mm). The spring ends can sit
under the back wall. Whether a cell goes in without a fight is for the
print to show: the springs have under 1 mm of travel left when a cell
is in, by the drawings.

Options considered: cells under the PCB (about 18 to 20 mm, the first
draft), cells end to end along the back (a narrower body, about 32 mm, but
10.5 mm of cell under most of the PCB), contact tabs bent onto pads at the
PCB's edge (the solder joints would carry the springs through a 5.5 mm
lever, and the cells would sit too high for 14 mm), and the bridge in the
door (the door would carry both springs). All rejected.

### 4. Key mechanism: SMD tactile switches under printed caps

| Option | Click | Parts | Home-printable | Cost at 10 units |
|--------|-------|-------|----------------|------------------|
| SMD tactile switches on the PCB, printed caps in printed guides | Crisp, set by the switch | Switches placed by the assembler | Yes | Low |
| Silicone rubber keypad over carbon pads | Soft, set by the dome | Custom mold | No | High setup |
| Printed TPU membrane over tactile switches | Muted | Same switches | Yes, with TPU | Low |

Tactile switches under printed caps. The switch sets the force, so the
"every press clicks" range is met by choosing a switch rated in it, for
example a 160 gf (1.6 N) or 250 gf (2.5 N) part. The part number is picked
in the PCB change from the assembler's stock.

The switch picked there travels 0.2 mm (plus or minus 0.1), about one
printed layer, so a loose cap under the front wall would either rattle or
hold its switch down. Each cap therefore gets a 0.8 mm flange under the
front wall, a guide sleeve at least 3 mm long, a 1.8 mm nub on the
switch's stem and a thin foam pad between nub and stem to take up the
print's tolerance. The enclosure change tests that against one navy key
mat with flexure webs, clamped between shell and board, which has no
loose parts. A TPU membrane stays an option if both rattle.

The first caps, in `mockup.py` since 2026-12-20, differ from that plan
where the shell's real sizes left no room for it:

- A switch's stem top is 2.0 mm under the key face and the front wall
  is 1.2 mm, so 0.8 mm is all there is under the wall. The flange is a
  cone in that space: it widens 0.8 mm at 45 degrees and rests against
  the lower edge of the cap's opening. The cone centres the cap, and it
  lets the cap print with its top on the bed and no supports.
- No sleeve and no foam. The opening guides the cap over the wall's
  1.2 mm, and a 3.0 mm nub under the flange stops 0.1 mm short of the
  stem. Whether that rattles or holds a switch down is for the print
  to show.
- The d-pad ring has a 13.8 mm hole. Select stands in it and its flange
  rests in a recess under the ring's inner edge, so the ring keeps
  select in and the front wall keeps the ring in. The ring has a nub
  over each of its four switches and tilts on the wall's edge.
- The volume rocker has a nub over each switch and no pivot yet. A
  press on one end loads that end's switch; a press on the middle
  loads both.
- Caps stand 1.5 mm over the key face. Power's top is 0.3 mm under it.
- No symbols yet (decision 9).

`fit.py` fails the build when a cap shares space with the front half,
the board or another cap, at rest or pressed 0.4 mm, and `printable.py`
checks each cap as it prints. The front half did not change: its
openings were already a cap's size plus 0.3 mm, and its ribs stop
1.2 mm short of them.

### 5. Key repeat in firmware

The firmware repeats the d-pad and volume keys at 400 ms then 8 per
second, instead of relying on the Apple TV.

### 6. Pairing hold: back and Home for 3 seconds

A two-key hold cannot happen by accident in normal use, and it uses two
keys a user can find by touch. A dedicated pairing button was considered:
one more part and a pinhole in the shell. Rejected.

### 7. Status light: one LED under a printed light pipe

A single small LED under a translucent PETG light pipe, about 2 mm long:
the front wall's outside is 3.2 mm above the board. Orange, not teal: teal and cyan LEDs need about 2.6 V or more and
stay dark on low cells, while a low-current orange LED lights at 2 mA
with about 1.8 V across it (`docs/research/pcb-components/`). Colors and patterns: blinking for pairing mode, a short double
blink on a press when the battery is low (see `define-power`). RGB was
considered and rejected: more parts, more firmware, little gain.

### 8. Not a Siri Remote

The Siri Remote (2021) is about 36 by 136 by 9 mm, aluminum, with a
clickpad. This remote is wider and longer, swells to
14 mm at the battery end, is bright teal matte plastic, and has a
d-pad ring that clicks and no touch surface. No Apple
names or glyphs: the Home key shows a generic TV glyph, not Apple's.

### 9. Colors: teal shell, navy keys, off-white select and symbols

The owner asked for a remote that stands out. The shell is printed in a
PETG close to Antuna's brand teal (#4FD1C5), the keys in a deep navy close
to #1A2A44, and select in off-white close to #F2F4F8, so the key used most
is the one that catches the eye. Symbols are raised 0.4 mm on the caps and
printed off-white with a filament change at that layer, which any single
nozzle printer can do. Options considered: a navy shell with teal keys (a
calmer remote, easier to lose on a dark sofa) and an all-black remote with
a teal select (classic, does not stand out). Filament brands and exact
colors are picked in the enclosure change from test prints.

### 10. Shell prototype in code

`hardware/enclosure/mockup.py` builds the shell with build123d as three
parts, and `scripts/build-mockup.sh` writes them as STEP and STL:

- The front half: the key face and the side walls down to the
  board's top face, hollow, with a boss per screw. Each key has an
  opening through the front wall, the size of its cap plus 0.3 mm all
  round, and the status light has a 2 mm hole. The caps are separate
  parts (decision 4); the switches' tops are 2.0 mm under the face. The first two prints had the keys as
  bumps on a closed wall. Moving caps come with the enclosure change. Seven ribs cross it: one between Power and the
  d-pad, five between the keys and one on the wall between the board
  and the battery contacts. They stiffen the front wall and rest on the board's
  top face. An eighth runs lengthwise from the top wall to the first
  rib, 11 mm from the left edge, where no part stands. It was right of
  centre until the radio module moved to the centre of the top edge
  (`design-pcb-rev-a` decision 6). Each
  rib stops 1.2 mm short of a key's opening.
- The back half: the rest of the body, with a pocket the board drops
  into. Under the board it is hollow down to a 2 mm wall. The board
  rests on the pocket's ledge. A beam 6 mm wide crosses from wall to
  wall at each of its screws and takes the screw's head. Two beams
  1.2 mm wide cross between them, at 13 and 38.5 mm: the second print's
  back wall was stringy inside, where it bridged up to 21 mm. A disc on a
  narrow rib was tried first, and the slicer flagged the disc's sides
  as hanging. The beams stop 0.3 mm under the board: they print as
  bridges, and a bridge that sags must not lift the board. Each
  beam's first layer is left whole over its screw hole, and the screw
  pushes through it. The hollow
  ends 3.5 mm short of the board's end, so the door's groove and the
  fingernail slots are cut in solid. The battery end is solid around
  the bay.
- The battery door: a flat plate, flush with the back. Two tabs, 0.5 mm
  thick and 1.0 mm long, hook under the shell at the bottom end; they
  were 0.8 by 1.2 mm until the door grew 1.7 mm towards the rounded end
  (decision 3), where less of the back is left over them. At the other end a slot leaves a bar
  0.9 mm thick that bends back as its snap passes the shell's edge. The
  snap stands 0.6 mm out of the door's edge and the door has 0.3 mm of
  play along its length, so the snap always holds. Two
  slots beside the snap let a fingernail under the door's edge.

Key and part positions come from the board's placement file. The same
script exports the board as STEP and `fit.py` fails the build when any
part of the board shares space with either half. The export leaves out
the parts whose models are VRML, so the switches and the radio module
are checked as boxes of their datasheet sizes.

The back and the door print with their outsides up and their insides
on the bed, so the faces the hand touches need no supports. The front
prints the other way, with its face on the bed: the face is flat now,
every wall inside it stands on it, and nothing bridges. The second
print's front, printed inside down, was stringy inside and not flat.
The price is a butt joint: a
lip from one half into the other would have to hang below the bed. The
screws line the halves up. `printable.py` slices each part into 0.2 mm
layers and fails the build on a region with nothing under it, and on a
cantilever: a region over air that sticks out more than 3 mm past the
span of the places where it is held. Bridges and closed ceilings pass.
The limit comes from one case: Bambu Studio flagged an earlier front
half, where a floor under Power stuck out 4.1 mm. It is this repo's rule,
not the slicer's, so a slicer can still object to a part that passes.
The bay was 45 mm long in the first three prints, so bare cells did not
slide. It now has the contacts' slots and its real length (decision 3),
and `fit.py` also fails the build when a contact plate or a cell shares
space with a half or the door.

The first mock-up was a solid shape in two parts, pinned with filament
and glued. Printed, it could not be opened or closed, and said nothing
about the joint or the door.

Options considered: a lip joint with one half printed outside down (a
supported, rough back), a door that slides on rails (a curved or thick
door, and rails that need supports) and a door with a sprung hook
standing up from it (the hook would point into the bed). All rejected.

### 11. Screws through the PCB

Six M2 by 6 mm self-tapping screws go in from the back, each in a
counterbore. Four pass through unplated 2.2 mm holes in the PCB, at
35/25, 5/52, 35/68 and 5/82 mm (x/y on the board), into bosses in the
front half; two more beside the battery bay, at 4.6/143 and 35.4/143 mm,
hold the bottom end shut. Each has 2.0 mm of back under its head, passes the 1.6 mm board
and has 2.4 mm of thread in its boss, and the pilot hole runs 0.5 mm past the
screw's tip. The board lies in its pocket, clamped
between the front half's bosses above and the back half's beams
below, so it needs no notches. The top left
corner has no screw, since steel beside the antenna detunes it. The
prototype shows whether that corner gapes; a printed hook there is the
fix if it does. The PCB sits 2 mm inside the outline all round.

Clips alone were considered: no tools, but nothing clamps the board
against the switches' push, and printed clips wear. Rejected.

The shell opens with a screwdriver, and the programming pads face the
front shell, so a finished remote is updated over Bluetooth, not by
cable. The cable is for bare boards.

### 12. No opening in the top wall

The top wall had a 6 mm hole for the IR LED's lens. The LED went with
infrared on 2026-11-29 and the wall is closed. Bluetooth passes PLA and
PETG.

A window of IR-pass acrylic was considered while the LED was there.
Rejected for rev A.

## Risks / Trade-offs

- Nothing here has been held yet: tasks 1.2 and 2.1 to 2.3 are open. The
  viewing keys span 70 mm, and a hand at the battery end covers mute and
  volume with the base of the thumb. The paper cut-out and the printed
  prototype come before the enclosure change, and can move every key.
- Face down, the remote will lie on its caps, which stand 1.5 mm proud.
  Its own weight, under 75 g, is less than one switch's 260 gf, but a
  hand or a cushion pressing on the back can press a key. The buttons
  spec's face-down scenario is tried once there are caps.
- No metallic or carbon-filled filament, and no metallic label, near the
  top left corner: the antenna is there.

- Printed caps can wobble in printed guides. The enclosure change sets
  clearances from test prints.

## Open Questions

- Filament brands and how close they get to the brand colors.
