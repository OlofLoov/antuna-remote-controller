# Wrap-up

I wanted to see what today's AI tools can do, so I picked a simple
project to test them on: a remote with real buttons for my Apple TV.
Twenty-five days after the first commit, my own circuit board paired
with the Apple TV and worked on the first try.

The gadget is not the point. The point is how little of it I did.

I did not draw a schematic, route a trace, model a shell or write a
line of firmware. I prompted Claude Code, made the decisions, printed
the parts and held the programming cable against the board. What I
brought was ordinary engineering practice:

- **Specs first.** Every piece of work starts as a spec with its
  decisions and a task list (OpenSpec).
- **Prove the risky part early.** The Bluetooth link was tried on a
  dev kit while the board was being made.
- **Everything as code.** The board (KiCad from scripts, Freerouting),
  the shell (build123d) and the firmware (Zephyr on an nRF54L10) live
  in one repo.
- **Automated checks.** Electrical rules, design rules and fit run on
  every push. The build stops if the board does not fit the shell.
- **Iterate on prototypes.** The shell was printed, tried and changed
  several times.

JLCPCB made and assembled the board. The shell was printed at home.

Still to do: sleep, so two AAA cells last months and not days, and the
key caps.

github.com/OlofLoov/antuna-remote-controller
