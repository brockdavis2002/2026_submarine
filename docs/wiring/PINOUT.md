# Wiring and pinout

This page describes the active four-thruster configuration. GPIO numbers below are ESP32 GPIO numbers, not physical header-pin numbers.

## Signal flow

```mermaid
flowchart LR
  J[Surface joystick] -->|Ethernet TCP 3001| P[Onboard Raspberry Pi]
  P -->|UART 9600 8N1| E[ESP32 UART2]
  E --> M[Four ESCs and actuators]
  E --> S[MS5837 pressure sensor]
```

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

## Wiring rules

- Cross UART connections: Pi TXD → ESP32 GPIO16/RX2 and Pi RXD → ESP32 GPIO17/TX2.
- Use a common ground between the Pi and ESP32, but do not connect Pi 5 V to an ESP32 UART signal or use it as the ESP32 operating supply.
- Each ESC signal wire goes to its assigned GPIO and each ESC signal ground goes to ESP32 ground. ESC battery and motor wiring remains in the high-current power domain.
- The pump, solenoid, and light must be powered through their intended driver/power circuits. ESP32 GPIOs provide control signals only.
- MS5837 wiring is SDA → GPIO21, SCL → GPIO22, regulated sensor supply, and ground.
- Keep propulsion power disconnected while checking signal wiring and initial neutral ESC output.

For the full communications and power setup, see the root README and [Raspberry Pi documentation](../../rasberry_pi/README.md).
