## Context

Target: dev board only, no PCB revision. The question is whether
Bluetooth alone drives tvOS and Antuna, and what each button sends.

What we know, from the research of 2026-11-25:

- Apple's spec pages list an IR receiver on every Apple TV 4K, including
  the 2022 Wi-Fi model (support.apple.com/en-us/111839).
- Apple TV decodes Apple's NEC variant: 38 kHz carrier, NEC timing,
  address bytes 0xEE 0x87, then a command byte and a remote ID byte. The
  command's lowest bit is a parity bit over the command and the ID. A
  Flipper capture of the Siri Remote on an Apple TV 4K (2021), remote ID
  0x8C, gives Up 0x0A, Down 0x0C, Left 0x09, Right 0x06, Select 0x5C,
  Back 0x03, Play/Pause 0x5F (Flipper-IRDB,
  Streaming_Devices/Apple/Apple_TV_4K_Gen2.ir). Owners report old IR
  Apple Remotes working on 2021 and 2022 models with no setup (MacRumors,
  January 2023). Nothing newer is first-hand.
- Unfolded Circle tested a non-MFi composite BLE HID remote on an Apple TV
  4K with tvOS 17.4: consumer Menu Up, Down, Left, Right (0x42 to 0x45)
  navigate, Menu Pick (0x41) selects, Menu Escape (0x46) goes back, Play/Pause
  (0xCD) works, AC Back (0x224) does nothing, AC Home (0x223) acts as back.
  Keyboard arrows also navigate but were dropped from their profile because
  they "work better in YouTube & search" as consumer codes
  (github.com/unfoldedcircle/core-api, doc/bt/devices/AppleTV.md). Any
  consumer key wakes the Apple TV; reconnect from remote wake took about two
  seconds.
- Apple's WWDC 2016 session 210 says presses come from the Siri Remote,
  programmable IR remotes and Bluetooth keyboards alike. SwiftUI's
  onMoveCommand responds to arrow keys. No source tests a third-party app's
  handlers with either link, so Antuna's own behavior is the test.
- HDMI-CEC needs an always-on box on the HDMI cable. Companion and MRP are
  private, encrypted protocols with no microcontroller client that break
  across tvOS releases. HomeKit, Matter and Thread cannot navigate. None of
  them fits a handheld remote.

## Goals / Non-Goals

Goals: a logged pass or fail for each requirement on a named tvOS
version, and the code each button sends.

Non-goals: key layout, enclosure, certification, a full power budget.

## Decisions

### 1. Link: Bluetooth LE HID only

| Option | Setup | Line of sight | Parts | Certification if sold | Verdict |
|--------|-------|---------------|-------|-----------------------|---------|
| IR, Apple codes | None | Yes | MCU, IR LED, transistor | EMC self-declaration, no radio rules | Dropped by the owner |
| IR, Learn Remote | One pass in Settings | Yes | Same | Same | Dropped with it |
| BLE HID | Pair once in Settings | No | Pre-certified module | Radio declaration, Bluetooth SIG listing | Bench |
| HDMI-CEC | Enable CEC | No | Always-on HDMI box plus a second link | Depends on the box | Rejected |
| Companion or MRP | PIN pairing | No | Wi-Fi MCU and a private crypto stack | Radio declaration | Rejected |
| HomeKit, Matter, Thread | Home app | No | Thread module | Radio declaration | Rejected, no navigation |
| BLE game controller | Pair | No | Module plus MFi | MFi | Rejected |

The research put IR first, as the link with no setup and no radio rules,
and the first plan carried both. The owner decided on 2026-11-29 that the
remote carries Bluetooth only: one link, no line of sight, no LED in the
top end, and a board with five parts fewer. What it gives up is use
before pairing and a second way in for a key tvOS will not take over
Bluetooth. The bench shows whether any key is in that position.

### 2. Bench hardware: Nordic nRF54L15 DK

The PCB uses u-blox's NORA-B216 module (nRF54L10, the nRF54L15 with
1.0 MB of flash and 192 kB of RAM; `design-pcb-rev-a` decision 7). The
DK carries the nRF54L15 and builds for the nRF54L10 too, so the bench
runs the same chip family. The DK has an on-board debugger. One pin rule from
the nRF54L15 carries over to the PCB: only P0 and P1 pins can wake the
chip.

- Board: Nordic nRF54L15 DK,
  https://www.nordicsemi.com/Products/Development-hardware/nRF54L15-DK.
  Optional: u-blox EVK-NORA-B206 (the same module with the nRF54L15, Zephyr
  target `ubx_evknorab2`), to check the module's antenna and current.
  Source: Mouser or Digi-Key.

### 3. Bench firmware: Zephyr through the nRF Connect SDK

`firmware/bench` is a small application on the nRF Connect SDK (v3.4.3)
and its HID service. Nordic's `peripheral_hids_keyboard` sample showed
the Apple TV lists and pairs a third-party Bluetooth keyboard, and also
what to avoid: the sample shows a passkey on its log and waits for a
button press to confirm it. Left alone, pairing timed out after 30
seconds and the Apple TV dropped the link.

- BLE: one HID report map with three input reports. Report 1 is a
  keyboard report, report 2 is consumer control with a 16-bit usage
  field, so usages above 0xFF are not cropped, and report 3 is system
  control for System Sleep. No boot protocol. LE Secure Connections with
  Just Works bonding, because the remote has no display, bond keys in
  flash, a short ASCII device name.
- Shell: `hid key <usage> [hold-ms]`, `hid consumer <usage> [hold-ms]`,
  `hid system <usage> [hold-ms]`, plus `hid disconnect`, `hid unpair`
  and `hid maxwait <ms>` for the sleep and wake tests. The kit's four
  buttons send up, down, select and back for as long as they are held.
  A script that runs the test list from the Mac is still to write.
- After a disconnect the kit stays silent, as a sleeping remote would,
  and the next press starts advertising. With no bond stored it keeps
  advertising so the Apple TV can pair.
- The SDK version is pinned in `firmware/west.yml`.

Starting codes per button:

| Button | BLE consumer | BLE keyboard alternative |
|--------|--------------|--------------------------|
| Up | Menu Up 0x42 | Up Arrow |
| Down | Menu Down 0x43 | Down Arrow |
| Left | Menu Left 0x44 | Left Arrow |
| Right | Menu Right 0x45 | Right Arrow |
| Select | Menu Pick 0x41 | Return |
| Back | Menu Escape 0x46 | Escape |
| Play/Pause | Play/Pause 0xCD | none |
| Home | Menu 0x40 | none |
| Power | System Sleep 0x82, then Sleep 0x32, then Power 0x30 | none |
| Volume up | Volume Increment 0xE9 | Volume Up |
| Volume down | Volume Decrement 0xEA | Volume Down |
| Mute | Mute 0xE2 | Mute |

The Siri Remote drives the TV's volume either over HDMI-CEC through the
Apple TV or with the TV's own IR codes, which the Apple TV sets up. Volume
from this remote relies on the Apple TV passing consumer volume codes on
the same way; nothing confirms it yet. The owner decided on 2026-11-25
that the volume keys stay. If the bench shows the Apple TV does not pass
them on, the keys have no other path and the layout change decides what
becomes of them.

### 4. A press acts once

A press made while Bluetooth is reconnecting is held and sent once when
the link is up. A press that has waited too long by then is dropped, so a
key pressed at a sleeping Apple TV does not act long after. The bench
checks it with the "a press acts once" scenarios and sets how long is
too long.

### 5. Test list

Run on the Home screen and in Antuna (full-screen Live, the guide, search,
a movie), tapped and held:

1. Bluetooth pairing, the consumer codes, then the keyboard alternatives,
   with search focused.
2. Held up and down in Live: does Antuna zap once per step, and how fast.
3. First-press delay after the remote's idle disconnect, and after the
   Apple TV slept, and whether that press wakes the Apple TV.
4. Bond survives a power cycle.
5. DK current in idle connected and idle disconnected states, as a first
   number for the power change.
6. Home, Power and the volume and mute keys, with the Apple TV's volume
   control set to HDMI-CEC and then to IR.

## Risks / Trade-offs

- tvOS behavior can change in a point release. The bench log names the
  tvOS version and the session is repeated on each major tvOS.
- With one link, a key tvOS ignores over Bluetooth has no fallback, and
  the remote does nothing until it is paired.
- Behavior may differ by Apple TV model. The log names the model.

## Open Questions

- Whether a held key gives Antuna a smooth held zap or one step.
- Whether consumer Volume Up and Down reach the TV through HDMI-CEC.
