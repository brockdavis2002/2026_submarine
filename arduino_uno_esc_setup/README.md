# Arduino Uno Blue Robotics ESC test helper

This folder contains a temporary Arduino Uno utility for testing one Blue
Robotics Basic ESC at a time before connecting it to the ESP32.

The Blue Robotics Basic ESC is bidirectional by default, so it does not need
the ZTW-specific throttle calibration and running-mode programming procedure.

## Wiring

With the Uno powered from USB:

- ESC white signal wire -> Uno D9
- ESC black signal-ground wire -> Uno GND
- Leave any unused power/BEC wire disconnected and insulated
- Connect the ESC's motor wires to the brushless motor
- Remove the propeller and secure the motor before connecting the ESC battery

The Basic ESC uses the propulsion battery for motor power and does not provide
a BEC for the ESP32. Use a separate regulated logic supply for the ESP32.

## Arduino IDE

1. Open `esc_setup.ino` in the Arduino IDE.
2. Select **Arduino Uno** and the correct USB port.
3. Upload the sketch.
4. Open Serial Monitor at **115200 baud** with newline enabled.
5. Connect the ESC battery only after the motor is secured.

## Test commands

- `n` — neutral/stop at 1500 µs
- `r` — gentle reverse test at 1400 µs
- `f` — gentle forward test at 1600 µs
- `+` / `-` — change the pulse by 25 µs
- `x` — immediate neutral

Test one ESC and motor at a time. Begin with `n`, then use `r` or `f` briefly
at low output. Never begin with maximum output.

## Basic ESC signal range

| Pulse | Meaning |
|---:|---|
| 1100 µs | Maximum reverse |
| 1500 µs | Neutral/stop |
| 1900 µs | Maximum forward |

After testing, connect the ESC signal wires to the ESP32:

| ESC | ESP32 GPIO |
|---|---:|
| M1 | GPIO4 |
| M2 | GPIO18 |
| M3 | GPIO19 |
| M4 | GPIO23 |

The ESP32 firmware uses the same 1100–1900 µs range. The Arduino is only a
temporary test tool and is not needed during normal submarine operation.
