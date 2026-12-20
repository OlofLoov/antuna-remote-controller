# Rev A board, paired with the Apple TV

What was tested: one assembled rev A board on two AAA cells, running
`firmware/bench` built for `antuna_remote/nrf54l10/cpuapp` from commit
0b61e13, against the owner's Apple TV. The Apple TV model and the tvOS
version were not written down. The board ran from the chip's own
32 kHz oscillator. No log was recorded: the programming cable was off.

## apple-tv-link/pairs-over-bluetooth-from-the-apple-tv-settings

Done: the owner paired "Antuna Remote" from the Apple TV's Bluetooth
settings.

Seen: the owner reports it paired on the first try.

Result: pass on the owner's report.

## apple-tv-link/arrows-move-the-focus

Done: the owner used the remote's keys on the Apple TV.

Seen: the owner reports the remote "working as intended". Which of the
twelve keys were tried was not listed, so this log does not confirm
Home, Play/Pause, volume, Mute or Power one by one.

Result: pass on the owner's report, keys not itemised.

## Not tested

Each key by name, held keys, two keys at once, sleep and wake, a
power cycle, range, current, and the crystal Y1.
