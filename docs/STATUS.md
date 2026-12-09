# Current project status

## Working

- Four-thruster ESP32 control system builds and runs.
- Surface joystick control communicates over Ethernet through the onboard Raspberry Pi.
- UART2 communication between the onboard Pi and ESP32 is operational at 9600 baud.
- Startup safety lock requires the joystick to be centered before arming.
- Four ESCs initialize to neutral and respond to forward/reverse, yaw, and heave commands.
- Front-right motor direction has been corrected in the current configuration.
- Camera stream and surface controller launcher are operational.
- Lumen light toggle works.
- MS5837 pressure sensor returns pressure, temperature, altitude, and depth data.
- Surface-depth zero calibration works after the sensor wiring repair.
- Heartbeat failsafe stops all motors and runs the emergency ballast-emptying sequence for eight seconds.
- Debugging tools and test utilities are available in `controls/joystick/Tools/`.

## Remaining work

- Complete controlled pool testing without batteries or delicate electronics first.
- Confirm watertight integrity, seals, cable penetrators, and strain relief under immersion.
- Verify buoyancy, trim, stability, and the final ballast decision.
- Recheck all motor directions and thrust response at low power in water.
- Test pressure readings at known depths and record the results.
- Test the failsafe with the pump and valve safely isolated before enabling the complete ballast system.
- Finalize internal cable management and document any wiring changes.

The official operation video is available here: [Watch the submarine operation video on YouTube](https://youtube.com/shorts/wqr6cYexXAg?feature=share). It shows an outside-water system test.
