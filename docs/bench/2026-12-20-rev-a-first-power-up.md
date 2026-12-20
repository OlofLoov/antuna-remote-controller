# Rev A board, first power-up

What was tested: one assembled rev A board (NORA-B216, nRF54L10) on two
AAA cells, running `firmware/bringup` built from commit 8401970's
sources with SDK v3.4.3. Programmed from the nRF54L15 DK's debug-out
header through the TC2030-CTX-NL cable, held on the pads by hand. No
Apple TV in this test. The cells' voltage and the DK's supply setting
were not measured.

## pcb-assembly/programs-without-a-connector

Done: read the chip's name through the cable, then flashed.

Seen: with the cable on the pads the DK's debugger reported an
nRF54L10, so the cable switches the DK to the outside board. The first
flash was refused: the module ships with its debug port locked. A
recover (which erases the module) and flash then passed with the image
verified. The DK's supply setting was left as it was.

Result: pass. A new module needs `west flash --recover` once.

## pcb-assembly/each-key-reads-alone-and-together

Done: the owner held each of the twelve keys in turn.

Seen: the status light D2 came on for every key. At start the log
reported no key held. The log was not recorded while keys were
pressed, so the keys' names are not confirmed against the pin plan,
and keys were not tried in pairs.

Result: pass for each key alone, by the light. Names and pairs open.

## pcb-assembly/bluetooth-across-the-room

Done: scanned from a laptop on the same desk.

Seen: "Antuna rev A" at -47 dBm. The log shows the controller started
with the identity FA:D6:F3:90:29:FC. The board ran from the chip's own
32 kHz oscillator, not the crystal Y1, and was out of its shell.

Result: the radio works at desk range. Range in the shell not tested.

## Also seen

- The debug light D3 blinked once a second.
- Reset cause after flashing: 0x00000001.

## Not tested

The crystal Y1 (`crystal.conf`), current, low cells, range, and the
real remote firmware.
