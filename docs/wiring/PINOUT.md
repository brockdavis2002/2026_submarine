# Wiring and pinout

This page describes the active four-thruster configuration. GPIO numbers below are ESP32 GPIO numbers, not physical header-pin numbers.

## System wiring diagram

```mermaid
flowchart TD
  J[Surface joystick] -->|Ethernet TCP 3001| SP[Surface Pi]
  SP -->|Direct Ethernet| OP[Onboard Pi]
  OP -->|UART 9600 8N1| E[ESP32 actuator controller]

  E -->|GPIO4| ESC1[M1 ESC]
  ESC1 --> M1[Front-right horizontal motor]

  E -->|GPIO18| ESC2[M2 ESC]
  ESC2 --> M2[Front-left horizontal motor]

  E -->|GPIO19| ESC3[M3 ESC]
  ESC3 --> M3[Rear-right vertical motor]

  E -->|GPIO23| ESC4[M4 ESC]
  ESC4 --> M4[Rear-left vertical motor]

  E -->|GPIO27 PWM signal| L[Blue Robotics Lumen light]
  E -->|GPIO21/22 I2C| S[MS5837 pressure sensor]
  OP -->|USB camera| C[Onboard camera]
  OP -->|HTTP 8080| SP
```

The ESCs and motors are shown individually so each signal path can be tested separately. The camera connects to the onboard Raspberry Pi, not directly to the ESP32.

## ESP32 pin map

| ESP32 GPIO | Connect to | Function |
|---:|---|---|
| 16 | Pi TXD, physical pin 8 / GPIO14 | UART2 RX; commands into ESP32 |
| 17 | Pi RXD, physical pin 10 / GPIO15 | UART2 TX; telemetry to Pi |
| GND | Pi signal ground, physical pin 6 | Common UART reference |
| 4 | M1 ESC signal | Front horizontal motor, right side |
| 18 | M2 ESC signal | Front horizontal motor, left side |
| 19 | M3 ESC signal | Rear-right vertical motor |
| 23 | M4 ESC signal | Rear-left vertical motor |
| 26 | L298N IN1 | Ballast pump direction input 1 |
| 25 | L298N IN2 | Ballast pump direction input 2 |
| 33 | L298N IN3 | Solenoid driver input |
| 32 | L298N IN4 | Solenoid channel reference; firmware holds LOW |
| 27 | Lumen yellow wire | Light PWM control signal |
| 21 | MS5837 SDA | I2C data |
| 22 | MS5837 SCL | I2C clock |

## Individual ESC and motor wiring

| Pair | ESP32 signal GPIO | ESC signal connection | Motor location |
|---|---:|---|---|
| M1 | GPIO4 | M1 ESC signal wire | Front-right horizontal |
| M2 | GPIO18 | M2 ESC signal wire | Front-left horizontal |
| M3 | GPIO19 | M3 ESC signal wire | Rear-right vertical |
| M4 | GPIO23 | M4 ESC signal wire | Rear-left vertical |

For every ESC, connect the signal ground to ESP32 ground. Connect the ESC high-current battery wires to the propulsion power distribution and the three ESC output wires to its matching brushless motor. Do not power an ESP32 GPIO or the ESP32 3.3 V rail from propulsion power.

## Camera, light, and sensor

- **Camera:** connect the onboard camera to the onboard Raspberry Pi. The Pi serves it through MJPG-streamer on HTTP port 8080.
- **Lumen light:** black → common ground; red → the light's suitable 10–48 V supply; yellow → ESP32 GPIO27 PWM signal. GPIO27 is only a control signal and must not power the light.
- **MS5837:** SDA → GPIO21, SCL → GPIO22, regulated sensor supply, and common ground.
- **Pi-to-ESP32 UART:** Pi TXD → ESP32 GPIO16/RX2; Pi RXD → ESP32 GPIO17/TX2; Pi ground → ESP32 ground.

## Driver and safety notes

- The pump and solenoid are driven through the external L298N driver. Connect ESP32 GPIOs to the driver's inputs, not directly to the loads.
- Keep propulsion power disconnected while checking signal wiring and initial neutral ESC output.
- Test one ESC/motor pair at a time at low power with propellers removed or otherwise secured.
- Use a properly rated physical propulsion-power disconnect; do not rely on Ethernet or software as the only emergency cutoff.
