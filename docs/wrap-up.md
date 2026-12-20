# Wrap-up: from nothing to a remote that drives the Apple TV

Written 2026-12-20. The first commit was on 2026-11-25. On 2026-12-20 an
assembled rev A board, on two AAA cells, paired with an Apple TV and
drove it with firmware built from this repo.

This is a record of what was built, with which tools, and how each
part is built again. `CLAUDE.md` has the exact commands.

## What exists

- **Board, rev A.** 36 by 98 mm, two layers, a u-blox NORA-B216 module
  (nRF54L10), twelve key switches, two lights, pads for a programming
  cable, two AAA cells through a reverse-polarity FET. Five boards
  ordered from JLCPCB, two assembled.
- **Shell.** Three printed parts: front, back and battery door, held by
  six M2 screws. The battery contacts sit in slots in the back half.
- **Firmware.** A board definition for rev A, a bring-up program, and
  the bench firmware: a Bluetooth HID device whose twelve keys send
  consumer and system control codes.
- **Evidence.** Four logs in `docs/bench/`.

## What was proven, and how

| Claim | Evidence |
| --- | --- |
| An Apple TV pairs with a home-made Bluetooth HID remote, with no code | `docs/bench/2026-12-03-dev-kit-first-pass.md`, on a dev kit |
| Consumer codes 0x42, 0x43, 0x41 and 0x46 move the focus, select and go back | Same log |
| Up and down change channel in Antuna, and a held key zaps | Same log, on the owner's report |
| The board programs through bare pads, boots, reads every key and advertises | `docs/bench/2026-12-20-rev-a-first-power-up.md` |
| The board pairs with the Apple TV and works as a remote | `docs/bench/2026-12-20-rev-a-pairs-with-the-apple-tv.md`, on the owner's report, keys not itemised |

## Toolchain

Nothing was drawn in a GUI. Every tool below runs from a command line,
and the checks run in CI and in a pre-push hook.

| Job | Tool |
| --- | --- |
| Specs and changes | OpenSpec 1.16.0 |
| Schematic and board | KiCad 10.0.8, driven through `kicad-cli` and KiCad's Python API |
| Routing | Freerouting 2.5.0 |
| Fabrication and assembly | JLCPCB, parts from its library and LCSC |
| Enclosure | build123d 0.13.0, run through uv |
| Printing | A Bambu Lab P1S, 0.2 mm layers, no supports |
| Firmware | nRF Connect SDK v3.4.3 (Zephyr), installed and run with `nrfutil` |
| Programming | The nRF54L15 DK's debug-out header and a Tag-Connect TC2030-CTX-NL cable |
| Log | Segger RTT over the same cable |
| Checks | shellcheck, actionlint, a commit message lint, GitHub Actions |

## How each part is built

### Specs: OpenSpec

Work starts as a change in `openspec/changes/<name>/`: a proposal, a
delta spec with scenarios someone holding the remote can observe, a
`design.md` with each decision and the options weighed, and a task
list. Four changes are open:

| Change | Tasks done | Open |
| --- | --- | --- |
| `prove-the-apple-tv-link` | 4 | 10 |
| `define-keys-and-layout` | 12 | 10 |
| `define-power` | 0 | 7 |
| `design-pcb-rev-a` | 25 | 11 |

Bench logs cite requirements as `<capability>/<requirement-slug>`, and
`scripts/check-spec-refs.sh` fails the build when a cited requirement
does not exist. No change is archived yet, so `openspec/specs/` is
still empty.

### PCB

1. The schematic is a KiCad file, kept as text and reviewed as a diff.
   ERC runs on every push.
2. `scripts/build-board.sh` places every part from
   `hardware/pcb/layout/build_board.py`: the outline, the key
   positions, the module's keep-out, the screw holes.
3. `scripts/route-board.sh` routes it with Freerouting and refills the
   pours. DRC with schematic parity runs on every push.
4. `scripts/build-fab.sh` writes the Gerber and drill zip, JLCPCB's BOM
   and placement files, and a list of every part by supplier. CI
   attaches them to each run.

Each part's footprint was checked against its datasheet drawing, and
`docs/datasheets/manifest.tsv` lists every document with its revision
and hash.

### Enclosure

`scripts/build-mockup.sh` runs `hardware/enclosure/mockup.py`, which
reads the key positions from the board's placement export, so the
shell never holds a copied coordinate. The same script then fails the
build when:

- a part of the board touches the shell (`fit.py`),
- a battery contact or a cell does not fit the bay with the door on,
- a switch cannot be reached through its key's opening,
- a part would need supports to print (`printable.py`).

It writes STEP and STL files for the three parts, and
`contact-test.stl`, a 14 mm slice around the battery contacts for a
short test print.

The shell took several prints to get here. Each print's result went into
the design before the next change: the first grip was uncomfortable,
the second had no room for a board with parts, and the battery
contacts needed lips on both edges, then wider lips.

### Firmware

`firmware/west.yml` pins the SDK. `firmware/boards` holds the rev A
board: pins from the design's pin plan, checked against the
schematic's netlist. Two programs build for it:

- `firmware/bringup`: a heartbeat on the debug light, the status light
  on while a key is held, each key logged by name, and the radio
  advertising. Flash this first on a new board.
- `firmware/bench`: the HID remote. It also builds for the dev kit,
  where it was first tried against the Apple TV.

A new module ships with its debug port locked, so its first flash
needs `west flash --recover`.

### Pictures

`scripts/update-renders.sh` redraws the schematic, the board and the
shell into `docs/renders/`, and the push is refused when a source
changed and the pictures did not. Every commit carries pictures of its
own hardware.

## What went wrong on the way

- **The first radio module could not be ordered.** JLCPCB cancelled
  the pre-order of the Raytac module, so the design moved to the
  u-blox NORA-B206 and the board was laid out again, which a scripted
  layout made cheap. The NORA-B206 then turned out to have no stock,
  and the NORA-B216, with the same footprint, replaced it.
- **Nordic's keyboard sample did not pair.** It waits for NFC before
  advertising and asks for a button press to confirm a passkey, so the
  pairing timed out. The bench firmware pairs without a code.
- **Bonds were not stored at first.** The nRF54L needs the ZMS
  settings backend. Without it the build has none and says so only in
  a log line.
- **The battery contacts only fit lying on their sides.** They are
  17 mm long with their tabs, and the bay is 8.7 mm deep.

## What is not done

- **Sleep.** The bench firmware never sleeps and drains the cells in
  days. Waking on a key, reconnecting and sending the first press is
  the main firmware work left.
- **Codes for Home, Play/Pause, volume, Mute and Power** are not
  confirmed key by key.
- **The 32.768 kHz crystal** has not been run. Both programs use the
  chip's own oscillator.
- **Measurements:** current, low cells, range in the closed shell.
- **Keycaps.** The shell has openings over the switches and no caps.
- **`define-power`** has no task done.
- The Apple TV model and tvOS version are in none of the logs.
