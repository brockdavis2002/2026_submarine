"""Send diagnostic commands directly to the ESP32 through the Pi bridge.

Stop the normal joystick controller first.

Examples:
    python Tools/serial_command_test.py STATUS
    python Tools/serial_command_test.py PRESSURE
    python Tools/serial_command_test.py ZERO_DEPTH PRESSURE
    python Tools/serial_command_test.py STOP_ALL

Do not use motion or ballast commands with this tool unless the hardware is
restrained and the ballast outputs are intentionally connected.
"""
import sys
import time
import serial

PORT = "socket://192.168.1.1:3001"
BAUDRATE = 115200
TIMEOUT_SECONDS = 2


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python Tools/serial_command_test.py COMMAND [COMMAND ...]"
        )

    link = serial.serial_for_url(
        PORT,
        baudrate=BAUDRATE,
        timeout=TIMEOUT_SECONDS,
    )
    try:
        for command in sys.argv[1:]:
            print(f">>> {command}")
            link.write((command.strip() + "\n").encode("ascii"))
            time.sleep(0.5)

            reply = link.readline().decode("ascii", errors="replace").strip()
            print(reply or "(no response)")
    finally:
        link.close()


if __name__ == "__main__":
    main()
