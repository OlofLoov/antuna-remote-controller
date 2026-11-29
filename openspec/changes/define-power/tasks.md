## 1. Proposal

- [ ] 1.1 Review the proposal, the delta spec, design.md and tasks.md

## 2. Bench on the dev board

- [ ] 2.1 Measure idle connected, idle disconnected and per-press charge on the DK, as part of `prove-the-apple-tv-link` item 5
- [ ] 2.2 Write the life estimate from the measured numbers into design.md

## 3. Built in rev A

- [ ] 3.1 PCB rev A change draws the power path and the reverse polarity MOSFET per this design
- [ ] 3.2 Firmware for rev A measures the supply, warns at the threshold and reports battery level over Bluetooth

## 4. Verify

- [ ] 4.1 Each requirement has a test or a `docs/bench/` log citing `power/<requirement-slug>`
- [ ] 4.2 `openspec validate --all --strict`, `scripts/check-spec-refs.sh` and `/opsx:verify define-power` pass
