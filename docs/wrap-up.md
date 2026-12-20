# Wrap-up

I wanted a TV remote with real buttons for my Apple TV, so I built one.
Twenty-five days after the first commit, my own board paired with the
Apple TV and worked on the first try.

Nothing was drawn by hand. The whole remote is code in one repo:

- **Specs first.** Every piece of work starts as an OpenSpec change:
  what the remote should do, the decisions and a task list.
- **PCB.** KiCad, driven from scripts. A Python file places the parts,
  Freerouting routes the board, and one command writes the files
  JLCPCB needs to build and assemble it.
- **Enclosure.** build123d, also Python. The shell reads the key
  positions from the board, and the build fails if the board does not
  fit or a part cannot be printed without supports.
- **Firmware.** Zephyr on a Nordic nRF54L10. The remote is a plain
  Bluetooth keyboard-type device, so the Apple TV needs no app and no
  dongle.
- **Checks.** Electrical rules, design rules and fit checks run on
  every push.

I wrote almost none of this by typing. Claude Code did the work in the
repo while I made the decisions, printed the parts and held the
programming cable.

What is left: sleep, so two AAA cells last months and not days, and
keycaps.

github.com/OlofLoov/antuna-remote-controller
