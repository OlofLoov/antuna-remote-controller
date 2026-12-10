## Context

Target: PCB rev A. Sources: `docs/research/pcb-components/ble_module.md`
and `discrete_parts.md`, both from 2026-11-25, with datasheet links and
the values quoted here. Values marked "to confirm" come from a secondary
source or could not be read, and a task confirms them before layout.

The supply is two AAA cells straight to the circuit: about 3.2 V fresh,
2.4 V on NiMH, a warning at 2.2 V under load, and the board must still run
at 2.0 V.

## Decisions

### 1. Block diagram

```
 2 x AAA ──── Q2 P-FET (reverse polarity) ──── VBAT
                                                │
                                      U1 NORA-B216 (nRF54L10)
                                       VCC ── C2 4.7 µF
                                       XL1/XL2 ── Y1 32.768 kHz
                                       12 keys: P0/P1 ── SW1..SW12 ── GND (internal pull-ups)
                                       P2 out ── R3 ── D2 status LED ── GND
                                       SWDIO, SWDCLK, SWO, RESET, VDD, GND ── J1 Tag-Connect pads
                                       P1.12, P1.11 ── serial log pads
                                       P2 out ── R4 ── D3 debug LED ── GND
```

### 2. Parts

The board has no infrared parts. Rev A's first layout carried an IR LED
(Vishay TSAL6200) on a MOSFET and a 10 Ohm resistor, a 100 µF capacitor
for its pulses, and an IR receiver (Vishay TSMP96000) for learning a TV's
codes. The owner decided on 2026-11-29 that the remote carries Bluetooth
only (`prove-the-apple-tv-link` decision 1), so D1, R1, Q1, R2, C1, U2
and the receiver's filter and pull-up went. The 5 mm LED had set the top
end's height, and the receiver sat in ground the module wants to itself.

| Ref | Part | Datasheet values that decide it | LCSC | Alternate |
|-----|------|---------------------------------|------|-----------|
| U1 | u-blox NORA-B216-00B, nRF54L10 module (1.0 MB flash, 192 kB RAM), PCB trace antenna | VCC 1.7 to 3.5 V (3.8 V absolute maximum), reset needs at least 1.75 V; 14.3 x 10.4 x 1.9 mm; 31 GPIO; approved for Europe, UK, USA, Canada and five more; the DC/DC inductor and the 32 MHz crystal are inside; comes without firmware. Data sheet UBXDOC-1023859458-38975 R04, system integration manual UBXDOC-465451970-3345 R03 | C48541627, extended, $8.93; 26 at LCSC on 2026-12-01, none in JLCPCB's assembly stock (decision 7) | u-blox NORA-B206-00B, the same module with the nRF54L15 (1.5 MB, 256 kB), C42859754: same pads and pins, no board change. Out of stock at LCSC and JLCPCB on 2026-12-01 |
| C2 | Samsung CL05A475MP5NRNC, 4.7 µF 10 V X5R, 0402, on VCC beside pads A7 and A8 | u-blox asks for bypass capacitors close to the module where the supply needs them, the smallest nearest (manual section 3.3.2). The supply comes the length of the board from the cells, so it has one, and the track runs through it to the pads | C23733, basic | |
| C3 | Samsung CL10A106KP8NNNC, 10 µF 10 V X5R, 0603, on VBAT beside the battery wires | Holds the supply while a knock bounces a cell off its contact. The 100 µF that went with the IR LED had done that by the way | C19702, basic, 11.8 million at JLCPCB on 2026-12-01 | |
| Y1 | ECS ECS-.327-7-34B-C-TR, 32.768 kHz, 3.2 x 1.5 mm, on XL1/XL2 (pads B6, C6), no load capacitors | The module has no 32.768 kHz crystal and u-blox calls an outside one the way to the lowest sleep current (manual section 2.2.3). 7 pF load and 70 kOhm series resistance, 1.05 pF shunt and up to 1.0 µW drive, inside what the nRF54L15's oscillator takes: 6 to 9 pF load, at most 100 kOhm, at most 2.0 pF shunt, and it drives at most 0.5 µW (Nordic's datasheet, table "32.768 kHz crystal oscillator (LFXO)", read 2026-11-27). The chip sets the load with its internal capacitors, so the board has no footprints for load capacitors and the crystal's tracks have no stubs. The internal capacitors go from 3 to 18 pF in 0.65 pF steps; firmware asks for 7 pF less about 1 pF of pad and track. The cheapest 3215 crystal at LCSC, Epson's C32346, is 12.5 pF and out of range | C2450085, extended | HCI FC31M2-32.768-N07LLDTL, 7 pF, C5120558 |
| SW1 to SW12 | XKB TS-1187A-C-C-B tactile switch, 260 gf | 2.6 N, inside the 1.5 to 3.0 N requirement with margin either side; 5.1 x 5.1 mm body, 1.7 mm high (height code C), round 2.0 mm brass stem, travel 0.2 mm (XKB drawing TS-1187A-X-X-X rev A0). Pads A and B are one contact, C and D the other. KiCad's `SW_Push_1P1T_XKB_TS-1187A` matches the drawing: four 1.0 x 0.75 mm pads, 7.0 and 5.0 mm across their outer and inner edges, 4.5 and 3.0 mm the other way. 260 gf and 300,000 cycles (XKB spec SP-A0162-53) | C318889 | XKB TS-1187A-B-A-B, 160 gf (1.57 N, too close to the 1.5 N floor), C318884, basic part |
| Q2 | Diodes DMP2035U-7 P-channel MOSFET, SOT-23 | At most 62 mOhm at -1.8 V gate drive; about 9 mV drop at 150 mA | C110499, extended | AO3401A, C15127, basic, but only specified from -2.5 V, so not a swap for cells below that |
| D2 | Kingbright APTD1608LSECK/J4-PF, orange, 0603 | Forward voltage 1.8 V typical, 2.1 V max at 2 mA, bright at low current | C5879215, extended | Kingbright APTD1608LCGCK yellow-green, C5342733, about 50 times dimmer |
| R3 | 330 Ohm, 0603 | About 1.2 mA at 2.2 V and 4 mA at 3.2 V with a typical LED. The pin is on P2, which has no PWM, so firmware evens out the brightness by switching the pin from a timer | C23138, basic (LCSC's own stock was 0 on 2026-11-27) | Yageo RC0603FR-07330RL, C105881, 7.1 million in stock on 2026-11-27 |
| D3, R4 | Hubei KENTO KT-0603R, red, 0603, with 330 Ohm | A second light for bring-up, on a pin firmware drives, so it costs nothing when off. It is under the front shell with no opening, seen with the front off. A light on the supply itself was considered: about 1 mA all the time against a 17 µA budget. Rejected. Forward voltage 1.8 to 2.4 V at 20 mA (LCSC's listing), so it dims on low cells | C2286, basic, 8.2 million at JLCPCB on 2026-12-01; R4 as R3 | |
| BT1 | Two plated 1.0 mm holes on 11.5 mm centers for wires from the battery contacts. The contacts sit in the shell: Keystone 5204 (negative) and 5226 (positive) by the board, a 5213 bridge at the far end | The contact plates stand at right angles to the board, so the shell holds them and takes the springs' push (`define-keys-and-layout` decision 3). 49.5 mm between the plates for AAA (Keystone catalog page 42). PCB-mount AAA spring contacts are 11 to 20 mm tall, too tall for a 14 mm battery end | contacts not stocked, buy from Digi-Key | Keystone 230-1 board-edge contact, mounting to confirm |
| J1 | Tag-Connect TC2030-NL footprint | No part on the board; the TC2030-CTX-NL cable fits the DK's debug header. KiCad's `Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical` matches drawing TC2030-IDC-NL-FP rev B: six 0.787 mm pads at 1.27 mm, three 0.991 mm unplated holes, no paste. Layout rules from the drawing: no track or via between the pads, other copper 0.5 mm clear, which `antuna-remote.kicad_dru` checks. J1 and the test points are out of the BOM and placement file | none | 2 x 5 1.27 mm header |

### 3. Pin plan

Rules from the chip (the nRF54L10 is the nRF54L15 with less memory, one datasheet for both): only P0 and P1 can wake the chip or raise a pin
event (P2 cannot), and the 32.768 kHz crystal takes P1.00 and P1.01.

The module's 82 pads are a grid under it, 0.6 mm pads 1.1 mm apart, so
0.5 mm between neighbours: one 0.15 mm track fits through a gap, and no
via fits between pads. On two layers that decides the plan. A pad in the
outer ring leaves straight out. A pad one ring in leaves through the gap
beside its outer neighbour. Nothing deeper is used, except the crystal's
pad C6, the trace pad C4 and RESET on J3, which leave along a gap of
their own.

All the pins that can wake the chip are on the module's left side and
its bottom edge. The left side gives twelve, one per key. The bottom
edge gives two more, for the serial log.

| Net | Pin (pad) | Leaves |
|-----|-----------|--------|
| KEY_VOLDN, KEY_VOLUP, KEY_HOME, KEY_DOWN, KEY_LEFT | P0.03 (J9), P1.10 (H9), P1.05 (G9), P1.07 (F9), P1.08 (E9) | Left, outer ring |
| KEY_MUTE, KEY_PLAY, KEY_BACK, KEY_RIGHT, KEY_SELECT, KEY_UP, KEY_POWER | P1.13 (J8), P0.04 (H8), P1.04 (G8), P1.06 (F8), P1.14 (E8), P1.09 (D8), P0.02 (C8) | Left, through the gaps |
| LOG_TX, LOG_RX | P1.12 (B4), P1.11 (A3) | Bottom, to test pads TP3 and TP4. UARTE20 to 22 take any P1 pin |
| XL1, XL2 | P1.00 (B6), P1.01 (C6) | Bottom, to Y1 |
| SWO | P2.07 (C4) | Bottom. The chip's trace output, to J1's sixth pad; needs extra high drive |
| STATUS_LED | P2.09 (C1) | Right. Output only, high drive |
| DEBUG_LED | P2.05 (E1) | Right. Output only, high drive |
| SPARE_P2_04 | P2.04 (E2) | Right, to test pad TP6, for a fix by wire |
| SWDIO, SWDCLK, RESET | H2, J2, J3 | Right. Dedicated |
| VBAT | VCC (A7, A8, B7) | Bottom |
| Spare | P0.00 (A5), P0.01 (A6), P1.02 (C5), P1.03 (B5), P2.00 to P2.03, P2.06, P2.08, P2.10 | No-connect flags |

Every key wakes the chip on its pin, in latched detect mode against
erratum 114.

What this plan gives up against the first one:

- No spare pin that can wake the chip has a pad. P0.00 and P0.01 are on
  the bottom edge between the crystal's two tracks and the log pads, and
  P1.02 and P1.03 are two rings in. If a key's pin fails, the log pads
  are the two that can stand in.
- P0.02 and P1.13 each come out on two pads (C8 and G7, J8 and G5). The
  inner ones are left open.
- The NFC pads P1.02 and P1.03 carry nothing, so the leakage Nordic warns
  of between them does not arise.

Layout may swap pins within the same port rule to ease routing; the
schematic and this table change together.

What the firmware must do because of this board:

- Build for the nRF54L10: 1.0 MB of flash and 192 kB of RAM, against
  1.5 MB and 256 kB on the DK's nRF54L15, so the bench build is checked
  against the smaller memory map.
- Start from u-blox's Zephyr board for the module, `ubx_evknorab2` in
  github.com/u-blox/u-blox-sho-OpenCPU (also in Zephyr as of SDK
  v3.4.3). The remote's own board is `firmware/boards/antuna/antuna_remote`. It sets the 32 MHz crystal's load
  to the chip's internal capacitors at 14.25 pF, a value u-blox found for
  this module (manual section 4.2); another board's value detunes the
  radio. Set the regulator to DC/DC, and the 32.768 kHz crystal to
  internal load capacitors at 7 pF less about 1 pF of pad and track.
- Use high drive on P2.09 and P2.05. A standard-drive pin only promises
  0.5 mA at 0.4 V below the supply, and the lights take more.
- Drop a key's pull-up after it has been held for a minute: a stuck key
  draws about 0.23 mA through the 14 kOhm pull-up.
- Leave RESET alone during power-up (errata 100 and 103).
- Wake on keys with pin sense (`sense-edge-mask` on the GPIO node), not
  GPIOTE input events. Nordic's low-power course measures about 3 µA
  against about 20 µA.
- Keep the serial log's receiver off unless a cable is on: Nordic's
  forum gives about 130 µA for an nRF54L15 idling with UART receive
  enabled. Pull LOG_RX up.
- Turn the NFC peripheral off. Its two pads are not connected.
- Ask the Apple TV for connection parameters with a request after
  connecting. Apple's hosts ignore the preferred-parameters
  characteristic, and want the interval times (latency + 1) at 2 s or
  less and a supervision timeout over three times that.
- Advertise undirected to reconnect: Apple's hosts change their address,
  so directed advertising does not find them.

The chip's points come from the search of 2026-12-01 into what goes wrong
on nRF54L15 boards (Nordic's documentation, errata and forum, and
Zephyr's board files), the module's from u-blox's data sheet and manual.
Nothing in either was about tvOS itself; that stays for the bench.

### 4. Power checks

- Supply range: 3.2 V fresh is under the module's 3.5 V operating
  maximum. Lithium AAA cells (about 1.8 V each fresh) would put 3.6 V on
  it, over that and under the 3.8 V it survives, so the battery door
  label says alkaline or NiMH.
- Reset margin: at 2.0 V with about 1 Ohm per worn cell (to confirm on the
  bench), the radio's 10 mA sags the supply by about 0.02 V, far above
  the 1.75 V reset level. The board has no bulk capacitor: C2 and the
  module's own capacitors carry the radio. The
  `pcb-assembly/low-cells-keep-it-running` scenario checks this with a
  scope, and that a knock that bounces a cell off its contact does not
  reset the chip.
- Brown-out: the chip resets at 1.57 to 1.64 V (Nordic) and needs 1.75 V
  to start, so worn cells that sag below 1.75 V with no load will not
  start it.
- Status light: works from 2.2 V with a typical LED; a worst-case LED
  (2.1 V) can stay dark near 2.0 V, so the low-battery warning starts at
  2.2 V and is also reported over Bluetooth.

Current budget, alkaline, 200 presses a day:

| Load | Average |
|------|---------|
| nRF54L15 idle with RTC and RAM | 1.5 µA (datasheet) |
| Bluetooth connected with a long interval and latency | 5 to 15 µA (secondary source, to measure) |
| D2, key pull-ups | 0 when idle |
| Q2 gate leakage | about 0.03 µA typical at 3 V (DMP2035U figure 11) |

Worst case about 17 µA, or about 150 mAh a year, against about 1000 mAh
in an alkaline AAA pair: over six years, against the two-year
requirement.

### 5. Height

All parts on the top side. Tallest: the module at 1.9 mm, give or take
0.1, and the switches at 1.7 mm. Stack
over the keys: 0.5 mm of ribs, 1.6 mm board, 2.5 mm of room for the
parts and 1.2 mm front wall, 5.8 mm in a body 9 mm thick, with caps
1.5 mm proud.

Nothing stands taller at the top edge. The IR LED did, at 5.9 mm, and
the shell had a raised head over it; both are gone and the front is flat
(`define-keys-and-layout` decision 2).

### 6. Board

- Two layers, 1.6 mm FR-4 (JLCPCB's default), 36 by 98 mm, 2 mm inside the shell all round,
  the outline following the shell's top corners and stopping 1 mm short
  of the battery contacts.
- U1 in the centre of the top edge, antenna end on the edge, as u-blox
  asks (manual section 3.2.4.1): the module in the centre of a board
  edge, ground at least 10 mm to its other three sides, unbroken ground
  under it, and nothing tall within 10 mm of the antenna. The board has
  12.8 mm either side of the module. The shell's rounded corners take
  the outer top corners of that ground away, about 2.5 mm at 10 mm out.
- The antenna keep-out, from the data sheet's figure 5: no copper on
  either layer in a T under the antenna, 8.2 mm wide for 2.4 mm from the
  top row of signal pads, then 6.0 mm wide to the board edge. The six
  ground pads beside it sit in the top pour with a via each side.
- Rule areas: the T (no pour, tracks or vias); a band across the whole
  board level with the antenna (no tracks, on either layer); the whole
  module outline plus 0.5 mm on the bottom layer (no tracks); and under
  the crystal on the bottom layer (no tracks). `antuna-remote.kicad_dru`
  lets DRC pass only ground vias under the module and in the band.
- Under the module the top layer is drawn by `build_board.py`, track by
  track (decision 3). Nine ground vias stand in the open rows of the pad
  grid, and each ground pad has a track to one or to a neighbour that
  has. The bottom layer there is unbroken ground.
- The twelve key tracks leave the left side 0.55 mm apart, too close for
  a via each. `build_board.py` draws them on at 45 degrees until they are
  1.2 mm apart, 7.5 mm from the board's left edge, and ends each in a
  via. The router starts from those vias and stays out of the fan on
  both layers, so the bottom layer is unbroken ground from the module to
  7.3 mm left of it. Left alone the router put vias among the tracks
  and boxed one or two keys in on every run.
- Right of the module the six tracks leave 0.55 and 1.1 mm apart, and
  the router takes them from 0.4 mm outside it. The bottom layer
  carries a few of them on, so its ground is cut there from 1 mm right
  of the module.
- The supply capacitor C2 sits left of the module's bottom corner and
  the supply runs through it to pads A8, A7 and B7. Y1 stands upright
  below the module's left half: its tracks are 4 and 7 mm long with
  ground under them.
- Power at the top right, as in `front.svg`, 2.3 mm from the module. At
  1.7 mm it is lower than the module.
- The status light sits centred, 18.6 mm from the top, between the
  module and Up. It was at 14 mm, where the module now is. Its opening
  in the shell ends 1.4 mm above the d-pad's.
- Four unplated 2.2 mm holes for M2 screws, each with 2.5 mm around its
  centre free of copper for the shell's boss
  (`define-keys-and-layout` decision 11).
- Two plated holes at the bottom edge for the battery wires.
- Programming pads: `build_board.py` draws each pad's track straight out
  of the pad field and keeps the router out of it.
- Test points, all 1.0 mm pads on the top side: TP1 VBAT and TP2 GND by
  the battery wires, TP3 LOG_TX and TP4 LOG_RX below the module's right
  half, TP6 P2.04 right of Power. There is no TP5: it was the pad of a
  spare pin the first module had. The board is too dense for names in
  silkscreen.
- TP7 is a plated 1.0 mm hole in a 2.0 mm pad, in both ground pours at
  34/75 mm: a scope's ground wire is soldered into it.
- Bottom silkscreen: the board's name and revision, and the text JLCPCB
  swaps for its order number, so that does not land among the keys.
- No fiducials or tooling holes: the board is narrower than JLCPCB's
  70 mm minimum for assembly, so they add rails with their own.

### 7. Assembler: JLCPCB Standard PCBA

The module's pads are all under it, so it needs Standard PCBA with
X-ray. Every part is surface mount. Five boards made, two assembled.
Battery contacts come from Digi-Key; their two wires are soldered at
home.

The module was Raytac's AN54LQ-15 until 2026-12-01: the cheapest
nRF54L15 module with a chip antenna, $5.11 against $9.04, and laid out
first. JLCPCB had none. The owner ordered five through JLCPCB Global
Sourcing on 2026-12-01, and JLCPCB cancelled the order the same day:
"unable to be assembled", their stock answer, which does not say whether
they could not buy it or would not place it. The owner chose u-blox's
NORA-B206 that day: the same nRF54L15, and JLCPCB's parts search showed
57 in stock. Sending Raytac modules in as consigned parts was the other
way and would have kept the layout; it was not tried.

The 57 was wrong. The search still gave it after the order page showed
none, and LCSC, where JLCPCB's parts come from, had none either. The
NORA-B2 family shares one footprint and pinout (data sheet figure 5 and
table 6), so the owner chose the NORA-B216 on 2026-12-01: the
nRF54L10, 1.0 MB of flash and 192 kB of RAM, enough for a Bluetooth HID
remote. LCSC had 26 that day. JLCPCB's assembly stock had none, so the
modules are bought into JLCPCB's parts library from LCSC before the
board order, the route that failed for the Raytac module. JLCPCB took
this pre-order, and the owner ordered five boards with two assembled on
2026-12-01. If JLCPCB cancels after all, what is left is consigned
modules or soldering them at home.

Stock on 2026-12-01. A board takes one of each, twelve switches. The
module's number is LCSC's own; the rest are from JLCPCB's parts search,
which was wrong about the NORA-B206, so read them again on the order
page:

| Ref | Part | LCSC | In stock | Enough for 5 boards |
|-----|------|------|----------|---------------------|
| U1 | NORA-B216-00B | C48541627 | 26 at LCSC, 0 at JLCPCB | After the pre-order |
| SW1 to SW12 | TS-1187A-C-C-B | C318889 | 121,000 | Yes |
| Q2 | DMP2035U-7 | C110499 | 209,000 | Yes |
| D2 | APTD1608LSECK/J4-PF | C5879215 | 655 | Yes |
| Y1 | ECS-.327-7-34B-C-TR | C2450085 | 3,678 | Yes |

The switches, Q2, D2 and Y1 were read on 2026-11-30. The capacitors,
resistors and D3 are basic parts with millions in stock. Alternates, on
LCSC on 2026-11-26: TS-1187A-B-A-B (C318884) 338,960, AO3401A (C15127)
531,690, APTD1608LCGCK (C5342733) 1,395.

26 modules is a small stock. Pre-order them first.

### 8. Layout as code

`hardware/pcb/layout/build_board.py` builds the board from the schematic
netlist: outline, every part's position, the ground pours and the antenna
rule area. It runs in KiCad's Python with `pcbnew`
(`scripts/build-board.sh`). Positions are in shell coordinates, the ones
`front.svg` uses, so a key moves by editing one line. Freerouting 2.5.0
routes it from a Specctra export (`scripts/route-board.sh`), net classes
give the supply nets 0.3 mm tracks (0.4 mm until the module changed; the remote draws about 10 mA at most), and the board rules keep
every track at 0.127 mm or more. The thinnest on the board are 0.15 mm.
The router runs on one thread, so the machine's core count cannot change
its result. It stops when ten passes bring no gain, which can leave a
connection open, so the script runs it again from where it stopped, up
to five times.
`build_board.py` names every item by what it is and where it sits
instead of KiCad's random ids, so the same inputs write the same file and
a rebuild's diff shows only what moved. Freerouting gives the same routes
for the same board, so routing repeats too. The tracks that matter most
are not left to it: `build_board.py` draws everything under the module,
the keys' fan to the left of it, the crystal's, the supply capacitor's
and the programming pads' first millimetre, and locks them. The supply's
three ends, at C2, the programming pads and the battery, each get a via
in open board for the same reason as the keys' fan. The router
only counts a locked track as a connection when it ends on a pad's
centre. After routing,
`finish_board.py` stitches the two ground pours with vias on a 3 mm grid
and gives every leftover piece of pour its own via. The router takes the
pours for solid planes and can fence a few pieces in with tracks on both
layers, so it also checks that every piece reaches the rest and adds up
to three vias where one does not. Before routing, `build_board.py` gives every SMD ground pad its
own via on a short track, locked, so the router cannot box a ground pad
in and each pad has a short path to the bottom pour. A 0.4 mm rule area inside the
outline keeps tracks off the edge, since the router does not read
KiCad's edge clearance. Small passives and the status LED meet the pours through thermal
spokes, so both ends heat alike in reflow. The auxiliary origin is the
shell's top left corner, so the placement export for the enclosure is in
shell coordinates. DRC with schematic parity runs in CI and before each
push.

3D bodies are committed in `hardware/pcb/lib/models/`, so renders need
no download and look the same everywhere. KiCad's own models for the
passives, transistors and crystal are copied there under their
CC-BY-SA licence (`scripts/fetch-kicad-models.sh`). LCSC's models for
the module and the switch state no license, so
`hardware/pcb/lib/models/make_models.py` draws those two from their
data sheet dimensions instead.

Hand-placing in the KiCad editor was considered; it leaves no
record of why a part sits where it does and does not rebuild after a
schematic change.

Layout starts before the bench in `prove-the-apple-tv-link`, at the
owner's call on 2026-11-26, since no DK has been bought yet. If the bench
changes a pin or a part, the script rebuilds the board.

### 9. KiCad 10 with a repo-local library

KiCad 10.0.8. The schematic was first generated from decisions 1 to 3
with one net label per pin, so every connection reads by name, and is now
edited in KiCad. ERC runs in CI and in `scripts/fast-checks.sh`.

Library, `hardware/pcb/lib/`:

- U1's symbol and footprint are drawn here from u-blox's data sheet:
  the 82 pads from figure 5 (0.6 mm square, 1.1 mm apart, the four
  centre pairs half a pitch in, the six antenna ground pads 5.9 and
  7.4 mm above row F) and their names from table 6, which a script
  compared with the table's text. Column 9 is on the left in the top
  view and pad A1 is at the bottom right. u-blox's manual calls the same
  drawing a bottom view in one caption; the pattern is the same
  mirrored, so only the pad names depend on it, and the data sheet's pin
  figure settles those. The ground pads share one pin on the symbol and
  so do the three supply pads. Pin types were set by function so ERC
  means something; RESET is passive, since only the debugger drives it
  against the internal pull-up.
- `Battery_Wire_Pads_P11.5mm` is drawn here: two plated 1.0 mm holes on
  11.5 mm centers, the spacing of the 5213/5214 bridge's two contacts
  (.453 in on Keystone's catalog page 17), so each wire is under its cell.
- Everything else uses KiCad's own symbols and footprints, including
  `SW_Push_1P1T_XKB_TS-1187A`.

Why KiCad: its files are text and review as diffs, and `kicad-cli` runs ERC, DRC
and the fab outputs in CI. EasyEDA was considered for
its one-click ordering and rejected: its projects live in its cloud and do
not diff in git.

## Risks / Trade-offs

- The antenna is 2 mm from the shell's top wall and 2.5 mm under its
  front. u-blox asks for 10 mm between the antenna and the casing, which
  no handheld remote this size has. Plastic that close detunes the
  antenna and shortens the range. The range is measured in the shell
  before a second order.
- The shell's rounded corners cut the outer top corners off the ground
  u-blox asks for beside the module, and right of the module the bottom
  layer's ground is cut by tracks. u-blox reviews layouts only for
  products built on its reference designs, so no one outside has
  checked this one.
- Fifteen signal tracks run through 0.5 mm gaps between the module's pads,
  0.175 mm from the pads either side. JLCPCB's limit is 0.127 mm. A
  solder bridge there cannot be seen; the X-ray is the check.
- No spare pin that can wake the chip has a pad (decision 3).
- The remote has one link. A key tvOS will not take over Bluetooth has
  no other way in, and the bench in `prove-the-apple-tv-link` has not
  run yet. No order before it passes.
- The crystal's tracks leave between the module's pads, 0.25 mm from its
  supply pads, and the longer one is 7 mm. The bench checks that the
  crystal starts and holds its frequency with the radio on.
- Nothing protects the key lines or the battery wires from static
  beyond the module's own rating. The keys sit under plastic caps.
- XKB's specification gives 260 gf with no tolerance, so the margin to
  the 3.0 N limit is unknown until the bench measures it.
- JLCPCB has had none of three modules in its assembly stock, and
  cancelled the first pre-order tried (decision 7). The boards are
  ordered with the NORA-B216; until they ship, JLCPCB can still come
  back about the module.
- The module is rated for 1 kV of static on its pins (data sheet section
  4.1.1), below the 3 kV first read for the chip alone.
- Programming from the DK's debug-out header is the bring-up step
  Nordic's forum reports most trouble with. The DK does not power the
  target: the cells do, and J1 carries VBAT back as the reference. The
  DK's own supply is set to match (it starts at 1.8 V), and the cable
  stays short. The DK only switches to the outside target when the
  header's select pin is grounded there; whether the TC2030-CTX-NL cable
  does that through its ground wire is checked with a meter before the
  first flash. A J-Link is the fallback.

## Open Questions

None.
