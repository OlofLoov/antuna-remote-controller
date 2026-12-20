## 1. Proposal

- [ ] 1.1 Review the proposal, the delta spec, design.md and tasks.md
- [ ] 1.2 Order the parts in design.md decision 2

## 2. Bench firmware

- [x] 2.1 Pin the nRF Connect SDK in `firmware/west.yml` and add the build and flash commands to CLAUDE.md
- [x] 2.2 BLE HID: keyboard and 16-bit consumer control reports, bonding stored in flash
- [ ] 2.3 USB serial shell from design.md decision 3, and a script that runs the test list in decision 5
- [x] 2.5 Build the bench firmware for the rev A board too: its twelve keys send the starting codes in design.md decision 3, held for as long as the key is, with the log and the shell over the programming cable
- [x] 2.4 The rule from decision 4 for a press made while reconnecting

## 3. Bench session

A first pass on the dev kit is in `docs/bench/2026-12-03-dev-kit-first-pass.md`. The tasks below run on the rev A board.

- [ ] 3.1 Run the pairing, code and held-key tests (decision 5, items 1 and 2) and log them in `docs/bench/`
- [ ] 3.2 Run the sleep, wake and power-cycle tests (items 3 and 4) and measure current (item 5)
- [ ] 3.3 Run Home, Power, volume and mute (item 6), and record whether volume reaches the TV

## 4. Decision

- [ ] 4.1 Write into design.md each button's code and the rule for a press, with the bench result behind it; move any requirement the bench disproved out of the delta spec
- [ ] 4.2 If Antuna needs a change for something the bench found, propose it in the antenna repo and link it here

## 5. Verify

- [ ] 5.1 Each requirement has a bench log entry citing `apple-tv-link/<requirement-slug>`
- [ ] 5.2 `openspec validate --all --strict`, `scripts/check-spec-refs.sh` and `/opsx:verify prove-the-apple-tv-link` pass
