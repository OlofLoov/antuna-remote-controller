## 1. Proposal

- [ ] 1.1 Review the proposal, the delta spec, design.md and tasks.md

## 2. Confirm from datasheets

- [x] 2.1 Read Raytac's AN54LQ reference schematic and set L1 and the crystal with its load capacitors in design.md
- [x] 2.2 Check every pin in the pin plan against the module's pad drawing
- [x] 2.3 Confirm the TS-1187A's stem size from its datasheet
- [x] 2.4 Check live LCSC stock for every part and record the date in design.md
- [x] 2.5 Read u-blox's NORA-B2 data sheet R04 and system integration manual R03 for the module that replaced Raytac's on 2026-12-01: pads, pin names, supply range, antenna rules, what is inside the module

## 3. KiCad project

- [x] 3.1 Install KiCad 10, create `hardware/pcb/antuna-remote/` and `hardware/pcb/lib/`, and add the setup line to `scripts/setup.sh`
- [x] 3.2 Import each part's symbol and footprint and check it against its datasheet drawing
- [x] 3.3 Add `kicad-cli` ERC to CI and `scripts/fast-checks.sh`, and its command to CLAUDE.md

## 4. Schematic

- [x] 4.1 Capture the schematic from design.md decisions 1 to 3, with each part's LCSC number and alternate in its fields
- [x] 4.2 ERC clean, and a review of every net against design.md
- [x] 4.3 Check KiCad's TS-1187A footprint against XKB's drawing (`xkb-ts-1187a-drawing.pdf` in `docs/datasheets/manifest.tsv`) and pin its hash
- [ ] 4.4 Owner review of the schematic in KiCad
- [x] 4.5 Recheck the crystal's limits, the NFC pads' leakage and the supply limits against Nordic's nRF54L15 datasheet (the web edition, read 2026-11-27; it shows no version number)

## 5. Layout

- [ ] 5.1 Wait for `prove-the-apple-tv-link` to pass its Bluetooth tests (waived by the owner on 2026-11-26: layout goes ahead, the bench can still change it)
- [x] 5.2a Place parts to the board in `define-keys-and-layout` and keep the module's keep-out, in `hardware/pcb/layout/build_board.py`
- [x] 5.2b Route with `scripts/route-board.sh`, DRC clean with schematic parity, DRC in CI
- [x] 5.2c Send the layout to Raytac for their free review (dropped on 2026-12-01 with the Raytac module; u-blox reviews only designs built on its reference designs)
- [ ] 5.3 Export the placement file and a STEP model for the enclosure change. `kicad-cli pcb export step` skips the VRML bodies, so first draw STEP bodies for the switches and U1. Add a table of what the placement file lacks: the switch stem's top, the screw holes and the outline
- [x] 5.4 Add C3, the serial log pads, two spare-pin pads, SWO on J1, the debug light, a ground hole for a scope and the bottom silkscreen marks
- [x] 5.5 Swap U1 for u-blox's NORA-B206: symbol and footprint from the data sheet, L1 and TP5 out, the module to the centre of the top edge, every pad under it brought out by `build_board.py`, the status light, crystal and debug parts moved, routed and DRC clean
- [x] 5.6 Change U1's order number and part number to the NORA-B216 (same footprint and pins)

## 6. Order

- [x] 6.1 Pre-order five NORA-B216-00B (C48541627) into JLCPCB's parts library (2026-12-01)
- [x] 6.2a `scripts/build-fab.sh` writes the Gerber and drill zip and JLCPCB's BOM and placement files, and CI attaches them to each run
- [ ] 6.2b Upload them to JLCPCB, check every part's rotation in the placement preview and add what is turned to `hardware/pcb/fab/rotations.tsv`, read the quote and the DFM remarks, and tag `pcb-rev-a`
- [x] 6.3a Order five boards with two assembled (2026-12-01, U1 as C48541627 in the order's BOM)
- [x] 6.3b Order the battery contacts from Digi-Key (2026-12-01, with the nRF54L15-DK and a Nordic PPK2 as the bench supply)
- [x] 6.3c Order the TC2030-CTX-NL cable (2026-12-01, from Tag-Connect, normal orientation)

## 7. Bring-up

- [x] 7.0 Before the first flash: check with a meter that the Tag-Connect cable grounds the DK debug-out header's select pin, and set the DK's supply to the cells' voltage (2026-12-20: not measured; the DK's debugger read an nRF54L10 through the cable, and the flash passed with the supply setting left alone)
- [x] 7.0b A Zephyr board for rev A (`firmware/boards`) and a bring-up program (`firmware/bringup`): a heartbeat on D3, D2 on while a key is held, each key logged by name on TP3 and over the cable, and the radio advertising. First run on a board 2026-12-20: `docs/bench/2026-12-20-rev-a-first-power-up.md`
- [ ] 7.1 Program over the Tag-Connect cable, check each key alone and in pairs, and log it in `docs/bench/`
- [ ] 7.2 Measure idle current and the supply during presses on low cells on a scope, knock the remote to bounce a cell off its contact, and log them
- [ ] 7.3 Check that the crystal starts and holds 32.768 kHz with the DC/DC and radio running, and each key's force with a gauge
- [ ] 7.4 Measure the radio's range in the closed shell, since the antenna sits closer to the plastic than u-blox asks

## 8. Verify

- [ ] 8.1 Each requirement has a test or a `docs/bench/` log citing `pcb-assembly/<requirement-slug>`
- [ ] 8.2 `openspec validate --all --strict`, `scripts/check-spec-refs.sh` and `/opsx:verify design-pcb-rev-a` pass
