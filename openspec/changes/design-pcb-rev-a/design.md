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
                                      U1 AN54LQ-15 (nRF54L15)
                                       VDD, DCC ── L1 4.7 µH
                                       XL1/XL2 ── Y1 32.768 kHz
                                       12 keys: P0/P1 ── SW1..SW12 ── GND (internal pull-ups)
                                       P2 out ── R3 ── D2 status LED ── GND
                                       SWDIO, SWDCLK, SWO, RESET, VDD, GND ── J1 Tag-Connect pads
                                       P1.09, P1.10 ── serial log pads
                                       P2 out ── R4 ── D3 debug LED ── GND
```

### 2. Parts

The board has no infrared parts. Rev A's first layout carried an IR LED
(Vishay TSAL6200) on a MOSFET and a 10 Ohm resistor, a 100 µF capacitor
for its pulses, and an IR receiver (Vishay TSMP96000) for learning a TV's
codes. The owner decided on 2026-11-29 that the remote carries Bluetooth
only (`prove-the-apple-tv-link` decision 1), so D1, R1, Q1, R2, C1, U2
and the receiver's filter and pull-up went. The 5 mm LED had set the top
end's height, and the receiver sat in the ground Raytac asks for beside
the module.

| Ref | Part | Datasheet values that decide it | LCSC | Alternate |
|-----|------|---------------------------------|------|-----------|
| U1 | Raytac AN54LQ-15, nRF54L15 module, chip antenna | VDD 1.7 to 3.6 V, reset needs at least 1.75 V; 13.7 x 9.5 x 1.8 mm (Nordic's list says 2.05 mm); 31 GPIO; FCC SH6AN54LQ, IC 8017A-AN54LQ, EU and UKCA declarations; System ON idle with RTC and 64 KB RAM 1.5 µA. Datasheet v1.3, raytac.com | C49419243, extended, Standard PCBA with X-ray | u-blox NORA-B206, the same nRF54L15 with a PCB trace antenna, C42859754, 14.3 x 10.4 x 1.9 mm, 1.7 to 3.5 V. It has to sit in the centre of a board edge with 10 mm of ground on its other three sides (system integration manual R03, section 3.2.4.1), so it needs the top end laid out again |
| L1 | Murata LQM18PN4R7MFRL, 4.7 µH 20 %, 0603, between DCC (pad 9) and DECD (pad 8) | Raytac reference circuit, datasheet v1.3 section 8. Without L1 the chip stays in LDO mode, which Nordic does not support for low power. 620 mA and 550 mOhm, against the 120 mA and at most 650 mOhm of the inductor in Nordic's reference design. Multilayer and shielded, beside the crystal | C114862, extended | |
| C2 | Samsung CL05A475MP5NRNC, 4.7 µF 10 V X5R, 0402, on VDD_NRF (pad 11) | Raytac reference circuit (their C10). DECD's 2.2 µF is inside the module | C23733, basic | |
| C3 | Samsung CL10A106KP8NNNC, 10 µF 10 V X5R, 0603, on VBAT beside the battery wires | Holds the supply while a knock bounces a cell off its contact. The 100 µF that went with the IR LED had done that by the way | C19702, basic, 11.8 million at JLCPCB on 2026-12-01 | |
| Y1 | ECS ECS-.327-7-34B-C-TR, 32.768 kHz, 3.2 x 1.5 mm, on XL1/XL2 (pads 12, 13), no load capacitors | The SDK expects it. 7 pF load and 70 kOhm series resistance, 1.05 pF shunt and up to 1.0 µW drive, inside what the nRF54L15's oscillator takes: 6 to 9 pF load, at most 100 kOhm, at most 2.0 pF shunt, and it drives at most 0.5 µW (Nordic's datasheet, table "32.768 kHz crystal oscillator (LFXO)", read 2026-11-27). The chip sets the load with its internal capacitors, which is why Raytac's reference marks both load capacitors NC; the board has no footprints for them, so the crystal's tracks have no stubs. The internal capacitors go from 3 to 18 pF in 0.65 pF steps; firmware asks for 7 pF less about 1 pF of pad and track. The cheapest 3215 crystal at LCSC, Epson's C32346, is 12.5 pF and out of range | C2450085, extended | HCI FC31M2-32.768-N07LLDTL, 7 pF, C5120558 |
| SW1 to SW12 | XKB TS-1187A-C-C-B tactile switch, 260 gf | 2.6 N, inside the 1.5 to 3.0 N requirement with margin either side; 5.1 x 5.1 mm body, 1.7 mm high (height code C), round 2.0 mm brass stem, travel 0.2 mm (XKB drawing TS-1187A-X-X-X rev A0). Pads A and B are one contact, C and D the other. KiCad's `SW_Push_1P1T_XKB_TS-1187A` matches the drawing: four 1.0 x 0.75 mm pads, 7.0 and 5.0 mm across their outer and inner edges, 4.5 and 3.0 mm the other way. 260 gf and 300,000 cycles (XKB spec SP-A0162-53) | C318889 | XKB TS-1187A-B-A-B, 160 gf (1.57 N, too close to the 1.5 N floor), C318884, basic part |
| Q2 | Diodes DMP2035U-7 P-channel MOSFET, SOT-23 | At most 62 mOhm at -1.8 V gate drive; about 9 mV drop at 150 mA | C110499, extended | AO3401A, C15127, basic, but only specified from -2.5 V, so not a swap for cells below that |
| D2 | Kingbright APTD1608LSECK/J4-PF, orange, 0603 | Forward voltage 1.8 V typical, 2.1 V max at 2 mA, bright at low current | C5879215, extended | Kingbright APTD1608LCGCK yellow-green, C5342733, about 50 times dimmer |
| R3 | 330 Ohm, 0603 | About 1.2 mA at 2.2 V and 4 mA at 3.2 V with a typical LED. The pin is on P2, which has no PWM, so firmware evens out the brightness by switching the pin from a timer | C23138, basic (LCSC's own stock was 0 on 2026-11-27) | Yageo RC0603FR-07330RL, C105881, 7.1 million in stock on 2026-11-27 |
| D3, R4 | Hubei KENTO KT-0603R, red, 0603, with 330 Ohm | A second light for bring-up, on a pin firmware drives, so it costs nothing when off. It is under the front shell with no opening, seen with the front off. A light on the supply itself was considered: about 1 mA all the time against a 17 µA budget. Rejected. Forward voltage 1.8 to 2.4 V at 20 mA (LCSC's listing), so it dims on low cells | C2286, basic, 8.2 million at JLCPCB on 2026-12-01; R4 as R3 | |
| BT1 | Two plated 1.0 mm holes on 11.5 mm centers for wires from the battery contacts. The contacts sit in the shell: Keystone 5204 (negative) and 5226 (positive) by the board, a 5213 or 5214 bridge at the far end | The contact plates stand at right angles to the board, so the shell holds them and takes the springs' push (`define-keys-and-layout` decision 3). 49.5 mm between the plates for AAA (Keystone catalog page 42). PCB-mount AAA spring contacts are 11 to 20 mm tall, too tall for a 14 mm battery end | contacts not stocked, buy from Digi-Key | Keystone 230-1 board-edge contact, mounting to confirm |
| J1 | Tag-Connect TC2030-NL footprint | No part on the board; the TC2030-CTX-NL cable fits the DK's debug header. KiCad's `Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical` matches drawing TC2030-IDC-NL-FP rev B: six 0.787 mm pads at 1.27 mm, three 0.991 mm unplated holes, no paste. Layout rules from the drawing: no track or via between the pads, other copper 0.5 mm clear, which `antuna-remote.kicad_dru` checks. J1 and the test points are out of the BOM and placement file | none | 2 x 5 1.27 mm header |

### 3. Pin plan

Rules from the nRF54L15: only P0 and P1 can wake the chip or raise a pin
event (P2 cannot), and the 32.768 kHz crystal
takes P1.00 and P1.01. The module brings 16 such pins to its edge, for 12
keys.

| Net | Pin (pad) | Port rule |
|-----|-----------|-----------|
| KEY_HOME, KEY_RIGHT, KEY_POWER | P0.00 (34), P0.01 (35), P0.03 (38) | Wake on any key; latched detect mode against erratum 114 |
| KEY_LEFT, KEY_DOWN, KEY_UP | P1.11 (4), P1.12 (5), P1.14 (7) | Same |
| KEY_SELECT | P1.07 (20) | Same |
| KEY_MUTE, KEY_BACK | P1.02 (15), P1.03 (16) | Same; the NFC pads, set to GPIO in firmware |
| KEY_PLAY, KEY_VOLUP, KEY_VOLDN | P1.04 (17) to P1.06 (19) | Same |
| STATUS_LED | P2.09 (32) | Output only, high drive |
| SWDIO, SWDCLK, RESET | 36, 37, 39 | Dedicated |
| SWO | P2.07 (30) | The chip's trace output, to J1's sixth pad; needs extra high drive |
| DEBUG_LED | P2.05 (28) | Output only, high drive |
| LOG_TX, LOG_RX | P1.09 (2), P1.10 (3) | Test pads TP3 and TP4. UARTE20 to 22 take any P1 pin; on P2 a UART gets fixed pins only and costs more current |
| SPARE_P1_08, SPARE_P2_04 | P1.08 (21), P2.04 (27) | Test pads TP5 and TP6, for a fix by wire. P1.08 can wake the chip, and is a clock pin and the ADC's reference input |
| Spare | P0.02, P0.04, P1.13, P2.00 to P2.03, P2.06, P2.08, P2.10 | No-connect flags |

Layout may swap pins within the same port rule to ease routing; the
schematic and this table change together. The plan follows where each
pad sits on the module, so that no track has to pass under it:

- P0.02 and P0.04 are on pads 41 and 40, inside the module's pad ring,
  where only a track under the module could reach them. Raytac's drawing
  keeps that area for ground, so they stay spare.
- Pads 2 to 13 face the channel left of the module, which also holds the
  inductor, the supply capacitor and the crystal. Only three key lines
  use it, and they are quiet, which matters beside the crystal. Select
  was the fourth, on pad 6; with the IR parts gone the router could not
  bring it out, so it moved to pad 20 on the bottom row.
- Pads 15 to 20 on the bottom row carry the keys further down the board.
- Pads 27 to 39 face right, toward Power, the programming pads, the
  status light, so the three P0 keys and the P2 output are there.
- The two NFC pads both carry keys, which idle high together. Nordic's
  datasheet (NFCT, "Pin configuration", read 2026-11-27) says to expect
  "some increased leakage current between the two pins" when they sit at
  different levels,
  and that both must be at the same level before a power-saving mode. It
  gives no figure. The pads have 5 pF each against 1 pF for other pins,
  which a key does not notice.

Module pads, from the AN54LQ datasheet v1.3 pin table and reference
circuit: P1.09 to P1.14 on pads 2 to 7, P1.00 and P1.01 (crystal) on 12
and 13, P1.02 to P1.08 on 15 to 21, P2.00 to P2.03 on 22 to 25, P2.04 to
P2.10 on 27 to 33, P0.00 and P0.01 on 34 and 35, SWDIO 36, SWDCLK 37,
P0.03 on 38, RESET 39, P0.04 on 40, P0.02 on 41. VDD_NRF 11, DCC 9,
DECD 8; GND on 1, 10, 14, 26, 42 and 43.

What the firmware must do because of this board:

- Set the NFC pads to GPIO (`nfct-pins-as-gpios` on the devicetree's
  `nfct` node). They are NFC pads after reset. Pull both key lines the
  same way, so they sleep at the same level.
- Use high drive on P2.09. A standard-drive pin only promises 0.5 mA at
  0.4 V below the supply, and the status light takes more.
- Drop a key's pull-up after it has been held for a minute: a stuck key
  draws about 0.23 mA through the 14 kOhm pull-up.
- Leave RESET alone during power-up (errata 100 and 103).
- Start from Raytac's own Zephyr board, `raytac/an54lq_db_15`: it sets
  the regulator to DC/DC and both crystals to the chip's internal load
  capacitors. Its 32.768 kHz value is for Raytac's crystal; this board's
  is 7 pF.
- Wake on keys with pin sense (`sense-edge-mask` on the GPIO node), not
  GPIOTE input events. Nordic's low-power course measures about 3 µA
  against about 20 µA.
- Keep the serial log's receiver off unless a cable is on: Nordic's
  forum gives about 130 µA for an nRF54L15 idling with UART receive
  enabled. Pull LOG_RX up.
- Turn the NFC peripheral off as well as setting its pads to GPIO;
  Raytac's board file enables it.
- Ask the Apple TV for connection parameters with a request after
  connecting. Apple's hosts ignore the preferred-parameters
  characteristic, and want the interval times (latency + 1) at 2 s or
  less and a supervision timeout over three times that.
- Advertise undirected to reconnect: Apple's hosts change their address,
  so directed advertising does not find them.

All of these come from the search of 2026-12-01 into what goes wrong on
nRF54L15 boards (Nordic's documentation, errata and forum, Raytac's
data sheet v1.3 and Zephyr's board files). Nothing in it was about tvOS
itself; that stays for the bench.

### 4. Power checks

- Supply range: 3.2 V fresh is under the 3.6 V maximum. Lithium AAA cells
  (about 1.8 V each fresh) would put 3.6 V on the module, at the limit, so
  the battery door label says alkaline or NiMH.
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

All parts on the top side. Tallest in the key area: the module at 1.8 mm
(2.05 mm per Nordic's list) and the switches at 1.7 mm. Stack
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
- U1 in the top left corner, antenna end up. Raytac's drawings (datasheet
  v1.3 sections 2.2 and 2.3) put the module's antenna end on a board
  edge, ground pour under and around the module with only ground vias
  under it, no ground under the antenna end, and at least 15 mm of ground
  to the module's right. The no-ground area is a T, 3.3 mm deep: 7.35 mm
  wide between the corner ground pads for the first 1.2 mm, then the
  module's full 9.5 mm.
- The board steps down 3 mm left of x = 19.4 mm so the antenna end sits
  on that edge; the module sits 0.3 mm in from it so its corner ground
  pads keep the fab's edge clearance. Right of the step, 2.9 mm from the
  module, the board reaches the top edge. That part has
  no pour, so the ground ends level with the antenna end, as in the
  drawing.
- Rule areas: the T (no pour, tracks or vias); a band across the antenna
  end from the left edge to 3.5 mm right of the module (no tracks or
  vias); from there to 15.5 mm from the module, level with the antenna
  (no tracks); the inside of the pad ring (no tracks); the
  whole module outline plus 0.5 mm on the bottom layer (no tracks); and
  under the crystal on the bottom layer (no tracks). `antuna-remote.kicad_dru`
  lets DRC pass only ground vias under the module and beside the
  antenna. No pour in the T, no track under the module or in the band,
  and from the module's right edge 15 mm of ground level with the
  antenna that no track crosses on either layer.
- The module's supply and crystal pads (8 to 13) face the left edge, 5 mm
  away. L1, C2 and Y1 sit beside their own pads there, and
  `build_board.py` draws their tracks: the crystal's are 1.6 and 3.4 mm
  long with ground under them, and the DC/DC's two are 2.8 and 5.0 mm at
  0.3 and 0.25 mm wide. The four key lines from pads 4 to 7 pass under L1
  on the bottom layer, left of the crystal.
- Power at the top right, as in `front.svg`.
- The status light sits centred, 14 mm from the top.
- Four unplated 2.2 mm holes for M2 screws, each with 2.5 mm around its
  centre free of copper for the shell's boss
  (`define-keys-and-layout` decision 11).
- Two plated holes at the bottom edge for the battery wires.
- Programming pads: `build_board.py` draws each pad's track straight out
  of the pad field and keeps the router out of it.
- Test points, all 1.0 mm pads on the top side: TP1 VBAT and TP2 GND by
  the battery wires, TP3 LOG_TX and TP4 LOG_RX left of the module's pads
  2 and 3, TP5 P1.08 under the module, TP6 P2.04 at its lower right
  corner. The board is too dense for names in silkscreen.
- TP7 is a plated 1.0 mm hole in a 2.0 mm pad, in both ground pours at
  34/75 mm: a scope's ground wire is soldered into it.
- Bottom silkscreen: the board's name and revision, and the text JLCPCB
  swaps for its order number, so that does not land among the keys.
- No fiducials or tooling holes: the board is narrower than JLCPCB's
  70 mm minimum for assembly, so they add rails with their own.

### 7. Assembler: JLCPCB Standard PCBA

The module needs Standard PCBA with X-ray. Every part is surface
mount. Five boards made, two or more
assembled. PCBWay is the alternate if JLCPCB has no stock of the module
and parts must be sent in. Battery contacts come from Digi-Key;
their two wires are soldered at home.

LCSC stock on 2026-11-26, read from LCSC's product API (`wmsc.lcsc.com`,
product detail by C number). A board takes one of each, twelve switches:

| Ref | Part | LCSC | In stock | Enough for 5 boards |
|-----|------|------|----------|---------------------|
| U1 | AN54LQ-15 | C49419243 | 0 | No |
| SW1 to SW12 | TS-1187A-C-C-B | C318889 | 111,060 | Yes |
| Q2 | DMP2035U-7 | C110499 | 218,185 | Yes |
| D2 | APTD1608LSECK/J4-PF | C5879215 | 655 | Yes |

Alternates: TS-1187A-B-A-B (C318884) 338,960, AO3401A (C15127)
531,690, APTD1608LCGCK (C5342733) 1,395.

L1, Y1 and the passives carry their LCSC numbers in the schematic, read
from the same API on 2026-11-27: L1 159,490, Y1 3,628 (alternate 1,270),
the 4.7 µF 2,558,550, and the resistors in the millions except the
330 Ohm at 0 in LCSC's own stock, a JLCPCB basic part to recheck in the
quote.

The module is the gap, and its alternate is out too. Digi-Key lists the
AN54LQ-15 as 3271-AN54LQ-15-ND, with small stock that varies by regional
site. The route: order it through JLCPCB Global Sourcing, which buys from
Digi-Key or Mouser into JLCPCB's warehouse (9 to 15 days, no refunds once
paid). If Global Sourcing cannot get it, buy from Digi-Key and consign the
modules to JLCPCB. Recheck the module just before ordering.

Other modules were checked in JLCPCB's parts search on 2026-11-29. No
Raytac nRF54L module was in stock, nor the MDBT42Q-512KV2 (nRF52832)
that was the alternate until then. u-blox's NORA-B206 was, 70 pieces at
$9.04 against the AN54LQ-15's $5.11. It has the same chip, but its
antenna rules move Power off the top edge, so it is the
alternate and not the choice.

### 8. Layout as code

`hardware/pcb/layout/build_board.py` builds the board from the schematic
netlist: outline, every part's position, the ground pours and the antenna
rule area. It runs in KiCad's Python with `pcbnew`
(`scripts/build-board.sh`). Positions are in shell coordinates, the ones
`front.svg` uses, so a key moves by editing one line. Freerouting 2.5.0
routes it from a Specctra export (`scripts/route-board.sh`), net classes
give the supply nets 0.4 mm tracks, and the board rules keep
every track at 0.127 mm or more. The thinnest on the board are 0.15 mm.
The router runs on one thread, so the machine's core count cannot change
its result.
`build_board.py` names every item by what it is and where it sits
instead of KiCad's random ids, so the same inputs write the same file and
a rebuild's diff shows only what moved. Freerouting gives the same routes
for the same board, so routing repeats too. The tracks that matter most
are not left to it: `build_board.py` draws the crystal's, the DC/DC's,
the supply capacitor's and the programming
pads' first millimetre, and locks them. After routing,
`finish_board.py` stitches the two ground pours with vias on a 3 mm grid
and gives every leftover piece of pour its own via. The router takes the
pours for solid planes and can fence a few pieces in with tracks on both
layers, so it also checks that every piece reaches the rest and adds up
to three vias where one does not. Before routing, `build_board.py` gives every SMD ground pad its
own via on a short track, locked, so the router cannot box a ground pad
in and each pad has a short path to the bottom pour; Raytac's layout
drawing does the same beside the module's pads. A 0.4 mm rule area inside the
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
datasheet dimensions instead.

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

- U1's symbol and footprint come from LCSC through
  `easyeda2kicad`, checked against the datasheet: its 43 pads match
  Raytac's top view (the import had the corner ground pads 42 and 43
  swapped, now fixed, and the side pads 0.05 mm too far out, moved to
  0.55 mm from the edge as on page 8). Pin types were set by function so ERC
  means something; U1's RESET is passive, since only the debugger drives
  it against the internal pull-up.
- `Battery_Wire_Pads_P11.5mm` is drawn here: two plated 1.0 mm holes on
  11.5 mm centers, the spacing of the 5213/5214 bridge's two contacts
  (.453 in on Keystone's catalog page 17), so each wire is under its cell.
- Everything else uses KiCad's own symbols and footprints, including
  `SW_Push_1P1T_XKB_TS-1187A`.

Why KiCad: its files are text and review as diffs, and `kicad-cli` runs ERC, DRC
and the fab outputs in CI. Symbols and footprints for LCSC parts come in
through `easyeda2kicad` into `hardware/pcb/lib/`, and each is checked
against its datasheet's drawing before use. EasyEDA was considered for
its one-click ordering and rejected: its projects live in its cloud and do
not diff in git.

## Risks / Trade-offs

- Right of the step the board reaches 3 mm past the antenna end, from
  2.9 mm right of the module, with no copper for the first 10 mm.
  Raytac's drawing shows nothing there. Raytac reviews layouts
  for free (sales@raytac.com); the board goes to them before any order
  (task 5.2c), with that question.
- The remote has one link. A key tvOS will not take over Bluetooth has
  no other way in, and the bench in `prove-the-apple-tv-link` has not
  run yet. No order before it passes.
- The crystal sits 2 mm from the DC/DC inductor. The inductor is
  shielded and the converter runs far above 32 kHz; the bench checks
  that the crystal starts and holds its frequency with the radio on.
- Nothing protects the key lines or the battery wires from static
  beyond the chip's own 3 kV. The keys sit under plastic caps.
- XKB's specification gives 260 gf with no tolerance, so the margin to
  the 3.0 N limit is unknown until the bench measures it.

- LCSC has no AN54LQ-15 (2026-11-26). The module
  comes through JLCPCB Global Sourcing or consignment (decision 7), which
  adds about two weeks and a markup.
- Early AN54LQ lots used nRF54L15 revision 1 silicon. The order asks for
  revision 2 (build code C00).
- The modules come with Raytac's test firmware, not blank (data sheet
  v1.3 section 8). The first flash may need a recover, which erases the
  chip.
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
