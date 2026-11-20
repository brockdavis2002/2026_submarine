# Joystick and ESP32 diagnostic tools

These tools are for setup and bench troubleshooting. Run them from the
controls/joystick directory. On the Raspberry Pi, activate the Pi-created
virtual environment first:

    cd ~/controls/joystick
    source .venv/bin/activate

Do not copy a Windows .venv to the Raspberry Pi. Create the virtual
environment on each operating system separately.

## 1. JoystickmappingTest.py

Reports the joystick name, axis count, button count, hat count, axis movement,
button presses, and hat movement.

    python Tools/JoystickmappingTest.py

The reported button and axis numbers are the zero-based pygame indexes used in
config.yaml. Use this tool whenever a controller button or axis is uncertain.

## 2. depth_test.py

Directly tests the pressure sensor through the onboard Pi and ESP32. It sends:

1. ZERO_DEPTH
2. PRESSURE

    python Tools/depth_test.py

Run this while the submarine is stationary at the water surface. The expected
result is a calibration response followed by a pressure response with depth
near 0.00 m.

Stop the normal joystick controller before running this tool so it is the only
client connected to TCP port 3001. The zero reference is stored in ESP32 RAM
and must be repeated after an ESP32 reset.

## 3. serial_command_test.py

Sends one or more diagnostic commands directly to the ESP32:

    python Tools/serial_command_test.py STATUS
    python Tools/serial_command_test.py PRESSURE
    python Tools/serial_command_test.py ZERO_DEPTH PRESSURE
    python Tools/serial_command_test.py STOP_ALL

STOP_ALL is safe for propulsion, but it does not replace the physical power
disconnect. Do not send ballast or motion commands with this tool unless the
submarine is restrained, the props are safe, and the intended hardware is
connected.

## Connection assumptions

These tools use:

    socket://192.168.1.1:3001

The onboard Pi forwards TCP port 3001 to the ESP32 UART2 link. If the tool
times out, verify:

    ping 192.168.1.1
    nc -vz 192.168.1.1 3001

The surface Pi needs pygame, pyserial, and pyyaml. Raspberry Pi OS can provide
pygame; the laptop may use pygame-ce. Both are imported as pygame by the mapper.
