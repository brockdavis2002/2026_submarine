# Current hardware and parts list

This is the current documented build. Exact battery capacities, motor model numbers, and ballast hardware may be updated after the pool test.

## Vehicle hardware

| Category | Current hardware | Notes |
|---|---|---|
| Main body | Orange cylindrical pressure chamber with clear front cover | Houses the protected electronics and camera |
| Frame | Orange stabilizer tubes, motor mounts, support rods, and cable reel | Stabilizer tubes are currently being evaluated for future ballast use |
| Propulsion | Four brushless thrusters with protective orange ducts | Two front horizontal thrusters and two rear vertical thrusters |
| ESCs | Four Blue Robotics Basic ESCs, bidirectional | One ESC per thruster; neutral is 1500 µs in firmware |
| Depth sensor | Blue Robotics MS5837 pressure sensor | I2C on GPIO21/GPIO22; surface-zero calibration supported |
| Camera | Onboard camera connected to the Raspberry Pi | Served through MJPG-streamer |
| Light | Blue Robotics Lumen underwater light | Red/black power and yellow PWM control signal |
| Ballast hardware | Pump and solenoid with L298N driver | Ballast is currently disconnected while the final design is evaluated |
| Communications | Ethernet link between surface and onboard Raspberry Pis | Onboard Pi transparently bridges TCP to ESP32 UART2 |

## Electronics

- ESP32 Dev Module actuator controller
- Onboard Raspberry Pi for Ethernet-to-UART bridging and camera streaming
- Surface Raspberry Pi or computer for joystick control and display
- Separate regulated logic supply for the Pi and ESP32
- Separate propulsion power distribution for the ESCs and motors
- L298N driver for the ballast pump and solenoid
- Thrustmaster T.Flight Hotas PS3 joystick
- Waterproof connectors, signal wiring, common grounds, and cable management hardware

## Software

- ESP32 Arduino/PlatformIO firmware
- Raspberry Pi ser2net Ethernet-to-UART bridge
- MJPG-streamer camera service
- Python joystick controller using pygame-ce, pyserial, and PyYAML

## Items still to confirm

- Final battery specifications and propulsion-current limit
- Final ballast design and whether it will remain installed
- Pool-tested neutral, direction, and trim settings
- Any replacement waterproof connectors or strain relief added after testing
