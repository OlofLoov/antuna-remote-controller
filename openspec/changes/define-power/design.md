## Context

Target: PCB rev A. Two AAA cells in series give about 3.2 V fresh,
2.4 V for NiMH, and about 2.0 V when alkaline cells are near the end. An
nRF52 runs from 1.7 V to 3.6 V. The radio is the largest load, about
10 mA for under a millisecond at a time.

## Decisions

### 1. The MCU runs straight from the cells

No regulator. The nRF52 runs across the whole cell range and its internal
DC/DC converter keeps the radio efficient. A buck or LDO was considered:
it adds quiescent current and parts and buys nothing in this range.

### 2. No IR LED driver

The first plan had an IR LED on a switched 10 Ohm resistor, with a
100 µF capacitor beside it for its 170 mA pulses. The owner dropped
infrared on 2026-11-29 (`prove-the-apple-tv-link` decision 1), and the
driver and the capacitor went with it. The radio module's own capacitors
carry its pulses.

### 3. Reverse polarity: P-channel MOSFET in the supply

A series Schottky diode was considered: simplest, but it drops about
0.3 V of the cells' range for good. A P-channel
MOSFET with its gate to ground conducts with a few millivolts of drop and
blocks backwards cells.

### 4. Battery measurement: the MCU measures its own supply

The nRF52's ADC reads its supply internally, so no divider and no idle
divider current. Warning level: 2.2 V under load for alkaline. For NiMH,
which sits near 2.4 V for most of its life and then falls fast, the same
threshold gives a late warning, which is accepted.

### 5. Idle behavior

Bluetooth stays connected with a long connection interval and peripheral
latency, so a press acts at once. The bench in `prove-the-apple-tv-link`
measures this against disconnecting when idle; if staying connected costs
more than the two-year life allows, the remote disconnects after an idle
period and the first press waits for the link (that change's decision 4).

### 6. Pairing and settings in flash

Bond keys and settings live in the MCU's flash, so a battery change loses
nothing. No coin cell or supercapacitor backup.

## Risks / Trade-offs

- The 24-month figure rests on a secondary-source current estimate until
  the bench measures it.

## Open Questions

- Whether the Apple TV shows a Bluetooth remote's battery level anywhere.
