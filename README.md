# Submarine — Updated Design 2026

Four-thruster submarine controller for the ECEN 461 project.

The current design uses a ground-station joystick, an Ethernet link to the
submarine, a transparent Raspberry Pi bridge, and an ESP32 actuator board. The
ESP32 drives four bidirectional Blue Robotics Basic ESCs, a ballast pump, a solenoid,
an underwater light, and an MS5837 pressure sensor.

## Project origin

This project was originally started with me, Blaine Freestone & Matthew
Wahlquist, but is currently being redesigned to operate more effectively and
remain stable, fixing some of the bugs that we had found in the last design:
[https://github.com/blainefreestone/submarine/tree/main](https://github.com/blainefreestone/submarine/tree/main)


## Documentation hub

Quick links to the project documentation and test tools:

- [Wiring and complete ESP32 pinout](docs/wiring/PINOUT.md)
- [Current hardware and parts list](docs/hardware/PARTS_LIST.md)
- [Current project status and remaining work](docs/STATUS.md)
- [Raspberry Pi, Ethernet, UART, camera, and surface-controller setup](rasberry_pi/README.md)
- [Surface-controller launcher documentation](rasberry_pi/surface_controller/README.md)
- [Joystick controller configuration](controls/joystick/config.yaml)
- [Joystick debugging and calibration tools](controls/joystick/Tools/README.md)
- [ESC setup and calibration utility](arduino_uno_esc_setup/README.md)
- [ESP32 firmware source](esp32_actuators/)
- [Joystick controller source](controls/joystick/)
- [Watch the Surface test submarine operation video](https://youtube.com/shorts/wqr6cYexXAg?feature=share)

## System signal flow

```text
Joystick computer
    │ Ethernet / socket://192.168.1.1:3001
    ▼
Transparent bridge in submarine Raspberry Pi
    │ UART, 9600 baud, 8N1
    ▼
ESP32 UART2: GPIO16 (RX2) and GPIO17 (TX2)
    ├── GPIO4  → M1 front horizontal ESC signal
    ├── GPIO18 → M2 front horizontal ESC signal
    ├── GPIO19 → M3 rear-right vertical ESC signal
    ├── GPIO23 → M4 rear-left vertical ESC signal
    ├── GPIO25/26 → ballast pump driver
    ├── GPIO32/33 → solenoid driver
    ├── GPIO27 → Lumen yellow PWM signal
    └── GPIO21/22 → MS5837 I2C
```

The Raspberry Pi bridge is treated as transparent: bytes sent by the joystick
computer are forwarded to the ESP32, and ESP32 responses are forwarded back.
The current ESP32 command parser listens to **UART2 on GPIO16/17**. Its USB
serial connection is for debug messages and is not the normal control input.

## ESP32 pin wiring

These are ESP32 **GPIO numbers**, not physical header-pin numbers.

| ESP32 GPIO | Connect to | Purpose |
|---:|---|---|
| 16 | Bridge TX → ESP32 RX2 | Commands into the ESP32 |
| 17 | ESP32 TX2 → Bridge RX | Telemetry/status back to the bridge |
| GND | Bridge signal ground | Required UART reference |
| 4 | M1 ESC signal | Front horizontal motor, right side |
| 18 | M2 ESC signal | Front horizontal motor, left side |
| 19 | M3 ESC signal | Rear-right vertical motor |
| 23 | M4 ESC signal | Rear-left vertical motor |
| 26 | L298N IN1 | Ballast pump direction input 1 |
| 25 | L298N IN2 | Ballast pump direction input 2 |
| 33 | L298N IN3 | Solenoid driver input |
| 32 | L298N IN4 | Solenoid channel reference; firmware holds LOW |
| 27 | Lumen yellow signal wire | Light PWM control |
| 21 | MS5837 SDA | I2C data |
| 22 | MS5837 SCL | I2C clock |
| GND | All signal-device grounds | Common logic reference |

### ESC connections

Connect each ESC signal wire to its assigned GPIO and connect each ESC signal
ground to ESP32 ground:

| ESC | Signal GPIO | Physical location |
|---|---:|---|
| M1 | GPIO4 | Front horizontal, right |
| M2 | GPIO18 | Front horizontal, left |
| M3 | GPIO19 | Rear-right vertical |
| M4 | GPIO23 | Rear-left vertical |

The ESC high-current battery wires go to the propulsion battery/power
distribution, and the three ESC motor wires go to their matching brushless
motor. Do not power an ESP32 GPIO or the ESP32 3.3 V rail from the propulsion
battery. Use the intended regulated logic supply.

The Blue Robotics Basic ESC does not provide a BEC, so power the ESP32 and
other logic from the separate regulated logic supply. Connect each ESC signal
wire and signal ground for the PWM reference; do not use the ESC to power the
ESP32.

The Blue Robotics Basic ESC is bidirectional by default. The temporary Arduino
tool in `arduino_uno_esc_setup/` is only for one-ESC-at-a-time signal testing.

### Motor layout and direction

The current mixer assumes M1 and M2 are the front horizontal motors, with M1
on the right and M2 on the left. M3 is the rear-right vertical motor and M4
is the rear-left vertical motor. The
front pair receives surge and opposite yaw commands; the rear pair receives
the heave command together. Sway is not available with this four-motor
geometry, and the ballast pump is retained for buoyancy/trim rather than
normal rise/dive control.

Test at low power with propellers removed. Confirm that both front motors
produce rearward thrust for forward command and both vertical motors produce
upward thrust for the rise command. If a motor moves opposite to the desired
direction, reverse that motor's coefficient in `controls/joystick/config.yaml`
or correct its motor/ESC phase wiring.

### Joystick ballast control

The joystick's self-centering left/right control is assigned to Axis 2:

| Control position | Ballast action |
|---|---|
| Left | Empty ballast / remove water |
| Center (`0.00`) | Stop the ballast pump |
| Right | Fill ballast / take in water |

Axis 2 reports negative values to the left and positive values to the right.
The ESP32 ballast command format does not change. The solenoid remains
automatically open while the pump is active and closes when the pump stops
unless manual override is enabled.

### Confirmed joystick assignments

| Input | Assignment |
|---|---|
| Axis 3 | Throttle forward/reverse |
| Axis 2 | Ballast: left empty, center stop, right fill |
| Axis 0 | Steering joystick: left negative, right positive |
| Axis 1 | Vertical joystick: forward negative, back positive |
| Button 10 | Toggle light |
| Button 3 | Toggle manual valve override |
| Button 4 | Request pressure/depth telemetry |

The current four-motor mixer uses Axis 0 for yaw and Axis 1 for heave. The
joystick test confirmed their polarity: Axis 0 is negative left and positive
right; Axis 1 is negative forward and positive back. If the vehicle turns or
moves vertically opposite to the desired direction, reverse the corresponding
axis's `invert` setting or motor-mixing sign after the low-power test.

## Ballast, solenoid, light, and sensor wiring

The ESP32 pins drive the **inputs** of the external driver circuits. Do not
connect a pump, solenoid, light, or other high-current load directly to an
ESP32 GPIO.

- L298N pump channel A: `IN1 → GPIO26`, `IN2 → GPIO25`; connect the pump to the
  channel-A output terminals and power the L298N from the pump supply.
- L298N solenoid channel B: `IN3 → GPIO33`, `IN4 → GPIO32`; connect the
  solenoid to the channel-B output terminals and power the driver from the
  solenoid supply.
- Blue Robotics Lumen light: connect **black → common ground**, **red → a
  suitable 10–48 V light supply**, and **yellow → GPIO27**. The ESP32 sends
  `1100 µs` for off and `1900 µs` for full brightness. Do not power a Lumen
  from the H-bridge's 5 V output; GPIO27 supplies only the PWM signal, not the
  light's power.
- MS5837: `SDA → GPIO21`, `SCL → GPIO22`, plus the sensor's correctly regulated
  supply and common ground. Follow the exact voltage requirements of the
  breakout board being used.

The pump command is `PUMP:1` for fill, `PUMP:-1` for empty, and `PUMP:0` for
off. The solenoid opens while the pump is active or when the manual override is
enabled.

## Command format

The joystick sends a complete heartbeat packet at 10 Hz:

```text
M1:0.000,M2:0.000,M3:0.000,M4:0.000,PUMP:0,SOL:0
```

Motor values are normalized from `-1.0` to `+1.0` and become ESC pulses as
follows:

| Normalized value | ESC pulse | Meaning |
|---:|---:|---|
| `-1.0` | `1100 µs` | Full reverse |
| `0.0` | `1500 µs` | Neutral/stop |
| `+1.0` | `1900 µs` | Full forward |

If the control heartbeat disappears for more than 500 ms, the ESP32 immediately
sends all four ESCs to neutral, opens the ballast valve, and runs the pump in
the empty direction for 8 seconds. The pump then stops and the valve closes.
Late heartbeat packets cannot interrupt this one-shot emergency sequence;
normal control can resume after it completes when a fresh heartbeat arrives.
`STOP_ALL` performs an immediate motor/pump/valve stop without starting the
automatic ballast-emptying sequence.

## Power-up and testing order

1. Remove all propellers and secure the motors.
2. Verify the logic regulator, common grounds, UART crossover, and pin mapping.
3. Power the ESP32/logic system first so it can provide neutral ESC pulses.
4. Connect propulsion power and confirm the ESCs arm without throttle.
5. Test the joystick controls and confirm Axis 2 left/center/right ballast
   behavior and the Button 3, 4, and 10 assignments.
6. Test the heartbeat failsafe with the propellers removed: interrupt the
   control link, verify the motors go neutral, confirm the valve opens and the
   pump runs in the empty direction for 8 seconds, then verify both outputs
   stop.
7. Test one motor at a time at low output, then test the front pair for
   forward/reverse and yaw.
8. Test the rear vertical pair together for rise/dive. If one vertical motor
   is mounted with the opposite thrust orientation, invert only that motor's
   `heave` coefficient in the joystick configuration.
9. Test the ballast driver and solenoid separately before placing the vehicle
   in water.

## Project folders

- `controls/joystick/` — ground-station joystick mapping and packet sender.
- `rasberry_pi/` — onboard Ethernet-to-UART bridge setup, static-IP and
  ser2net documentation, camera forwarding notes, and surface-Pi launcher
  files.
- `esp32_actuators/` — PlatformIO ESP32 firmware and hardware pin mapping.
- `arduino_uno_esc_setup/` — temporary one-ESC-at-a-time Blue Robotics ESC test utility.
- `simulations/pid/` — buoyancy and PID simulation files.

The surface Pi launcher is documented in
`rasberry_pi/surface_controller/README.md`. It waits for the onboard Pi at
`192.168.1.1:3001`, starts the joystick controller, and opens the camera
stream. The joystick controller has a startup neutral lock: all axes must be
centered for one second before the controller arms and sends live motor
commands.

The retained HiWonder smart-servo driver files are reserved for a possible
future camera-holder servo. The current main firmware does not assign a pin,
initialize a smart-servo bus, or register that servo, so it is not part of the
active wiring map above.

## Project photos

Recent build, integration, and controller photos:

![Submarine build photo 1](docs/images/submarine/1000031584.jpg)

![Submarine build photo 2](docs/images/submarine/1000031597.jpg)

![Submarine build photo 3](docs/images/submarine/1000031587.jpg)

![Submarine build photo 4](docs/images/submarine/1000031589.jpg)

![Submarine build photo 5](docs/images/submarine/1000031583.jpg)

![Submarine build photo 6](docs/images/submarine/1000031585.jpg)

![Submarine build photo 7](docs/images/submarine/1000031586.jpg)

![Submarine build photo 8](docs/images/submarine/1000031590.jpg)
