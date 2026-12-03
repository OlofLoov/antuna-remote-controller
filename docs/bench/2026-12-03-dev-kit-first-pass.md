# Dev kit, first pass against the Apple TV

What was tested: `firmware/bench` at commit e475f4a on an nRF54L15 DK,
against the owner's Apple TV. The Apple TV model and the tvOS version
were not written down. This was a quick check that the link works at
all. The full test list in the bench design waits for the rev A board.

## apple-tv-link/pairs-over-bluetooth-from-the-apple-tv-settings

Done: the owner opened Settings, Remotes and Devices, Bluetooth and
picked "Antuna Remote".

Seen: the kit showed up in the list and paired with no code. The kit's
log shows the link encrypted at security level 2 and the bond stored.
The kit advertises with the keyboard appearance (961). Nordic's
Quickstart samples, which are not HID devices, did not show up in the
list at all.

Result: pass for one Apple TV. Two Apple TVs not tried.

## apple-tv-link/arrows-move-the-focus

Done: the owner pressed the kit's buttons 0 and 1 on the Home screen.
They send consumer usages 0x42 and 0x43.

Seen: the focus moved up and down. Left and right were not sent. Held
keys on the Home screen and the search field were not tried.

Result: pass for up and down only.

## apple-tv-link/select-and-back

Done: buttons 2 and 3, consumer usages 0x41 and 0x46.

Seen: select opened the focused item and back left it.

Result: pass.

## apple-tv-link/a-press-acts-once

Done: 26 presses of the four buttons while connected.

Seen: the kit's log shows every press sent with 0 ms wait. The owner
saw no doubled or missed press. The first press after the remote slept
was not tried.

Result: pass while connected.

## apple-tv-link/up-and-down-change-channel

Done: the owner pressed and held up and down in Antuna. The kit was
not connected to the Mac, so there is no kit log for this part.

Seen: the owner reports the channel changed and a held key zapped
smoothly. Past the end of the list and a press while a channel loads
were not tried.

Result: pass on the owner's report.

## Not tested

Play and pause, Home, Power, volume and mute, sleep and wake, a power
cycle, and current. These wait for the rev A board.

## What we learned about pairing

Nordic's keyboard sample did not work as it ships. On this kit it
waits for NFC before it advertises, and it asks for a button press to
confirm a passkey, so the pairing timed out after 30 seconds. The
bench firmware registers no passkey callbacks and pairs without a
code.
