## 1. Proposal

- [ ] 1.1 Review the proposal, the delta specs, design.md, tasks.md and `boards/front.svg`
- [ ] 1.2 Print `boards/front.svg` at 100% on paper, cut it out, hold it, and adjust the board

## 2. Grip mock-up and shell prototype

- [x] 2.1 Add `hardware/enclosure/` with a pinned build123d environment and the build command in CLAUDE.md
- [x] 2.2 Write `mockup.py`: the wedge from design.md decision 2 with key bumps at the board's positions, exporting STEP and STL
- [x] 2.3 Print the first mock-up and try it (the owner, 2026-11-28: uncomfortable, and nothing to open; `docs/bench/2026-11-28-grip-mockup-1.md`)
- [x] 2.4 Update design.md with what the mock-up showed: decisions 2, 10 and 11
- [x] 2.5 Rebuild `mockup.py` as a hollow shell in three parts with screws and a battery door, and check the board against it in the build (`fit.py`)
- [ ] 2.6 Print the three parts (PLA or PETG, 0.2 mm layers, no supports), fit six M2 by 6 mm self-tapping screws and two AAA cells, try it with three hand sizes, and log it in `docs/bench/` citing `form-factor/balanced-in-the-hand`, `form-factor/thumb-reaches-the-viewing-keys` and `form-factor/battery-door-without-tools`
- [ ] 2.7 Update the board and design.md with what the prototype showed
- [x] 2.8 Rebuild the shell with a flat front, now that no part needs the head, and for a 1.6 mm board (JLCPCB's default thickness)
- [x] 2.9 Print the flat-front shell and try it (the owner, 2026-11-30: the grip is good; the door needed work to fit, the insides were stringy, the front was not flat, and there was no visible room for a board with parts)
- [x] 2.10 Rebuild the shell to take a real board: an opening over each key's switches in place of the bumps, 2.5 mm of room over the board, the front printed face down, and a build check that every switch can be reached
- [x] 2.11 Give the bay its real length and a slot for each battery contact, a way for the two wires under the board's end, and a build check that the contacts and two cells fit
- [ ] 2.12 Print it again, fit the contacts (the bridge with its legs cut off) and two cells, and check that the cells go in and out and that the door shuts. When the boards arrive, screw one in and press every switch through its opening
- [x] 2.13 Hold the spring and the button plates the way the bridge is held, with a lip in front of both upright edges, and write a small test piece of the contact end (the owner, 2026-12-10: the bridge stays in its slot, the two pole plates do not)
- [x] 2.14 Print `contact-test.stl` and check that the spring and the button plates stay in their slots with the cells out (the owner, 2026-12-11: they stay in, but sit loose)
- [x] 2.15 Wider lips for the pole plates, 2.2 and 1.6 mm, and the slot behind them 0.8 mm wide, 1.0 mm at the split
- [ ] 2.16 Print `contact-test.stl` again and check that the pole plates push in by hand, that the lips clear the spring and the button, and that the plates do not move once seated
- [x] 2.17 Key caps as printed parts: eight caps over the twelve switches, each kept in by a flange under the front wall, select kept in by the d-pad ring, with build checks that they fit at rest and pressed and print without supports
- [ ] 2.18 Print the caps, mount them with a board in the shell, and check that every key clicks, none rattles and none holds its switch down

## 3. Built in rev A

- [ ] 3.1 PCB rev A change places the keys, the switches, the status light and the battery contacts per this design
- [ ] 3.2 Enclosure rev A change builds the shell, caps, light pipe and battery door per this design

## 4. Verify

- [ ] 4.1 Each requirement has a test or a `docs/bench/` log citing `buttons/<requirement-slug>` or `form-factor/<requirement-slug>`
- [ ] 4.2 `openspec validate --all --strict`, `scripts/check-spec-refs.sh` and `/opsx:verify define-keys-and-layout` pass
