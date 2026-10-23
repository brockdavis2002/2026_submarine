# Raspberry Pi subsystem

The Raspberry Pi is used as the onboard network/serial bridge in the current
architecture. The joystick computer connects to the bridge over Ethernet, and
the bridge forwards the same command bytes to the ESP32 over a UART connection.

The Pi does not reinterpret the current four-motor control packet. Keep the
bridge configured as a transparent connection so the ESP32 receives lines such
as:

```text
M1:0.000,M2:0.000,M3:0.000,M4:0.000,PUMP:0,SOL:0\n
```

## Pi-to-ESP32 wiring

Use the bridge's TTL UART pins, not an unconfigured USB path, for the current
ESP32 firmware:

| Bridge signal | ESP32 connection | Purpose |
|---|---|---|
| Bridge TX | GPIO16 / ESP32 RX2 | Commands to ESP32 |
| Bridge RX | GPIO17 / ESP32 TX2 | Telemetry/status from ESP32 |
| Bridge GND | ESP32 GND | Common signal reference |

Configure this UART as **9600 baud, 8 data bits, no parity, 1 stop bit (8N1)**.
The UART signals must use compatible logic levels. Do not connect a 5 V UART
directly to an ESP32 GPIO without level shifting if the bridge outputs 5 V.

The ESP32 USB serial port is currently reserved for debug output at 115200 baud;
the command parser reads `Serial2` on GPIO16/17. A USB-to-serial bridge will not
control the ESP32 unless the firmware is deliberately changed to read that USB
serial port.

## Ethernet connection

The joystick configuration currently targets:

```text
socket://192.168.1.1:3001
```

The bridge should listen on that address/port and forward its payload to the
UART above. The joystick-side `115200` setting is the socket-side serial URL
default; the physical bridge UART remains `9600` as configured in the ESP32
firmware.

## Setup

```bash
./setup.sh
sudo reboot
```

The setup script installs Python, I2C support, and the legacy actuator-test
dependencies. It does not replace the separate transparent Ethernet-to-UART
bridge configuration.

## Running the legacy bench tests

```bash
source venv/bin/activate
python -m src.tests.test_motors
```

The files under `src/actuators/` and the PCA9685 configuration are retained for
bench testing and possible future actuators. They are not the current ESP32
four-ESC command path.

## Communication behavior

The joystick sends a complete packet at 10 Hz. The ESP32 expects the newline at
the end of each packet and stops the ESCs, pump, and solenoid if no valid
control packet arrives for more than 500 ms. ESP32 telemetry and debug lines
return through the bridge to the joystick logger.
