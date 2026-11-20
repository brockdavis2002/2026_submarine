"""Direct depth-calibration and pressure test.

Stop the normal joystick controller before running this tool so it is the
only TCP client connected to ser2net.

Run from controls/joystick:
    python Tools/depth_test.py

This sends ZERO_DEPTH, then PRESSURE, and prints the ESP32 replies.
"""
import time
import serial

PORT = "socket://192.168.1.1:3001"
BAUDRATE = 115200
TIMEOUT_SECONDS = 2


def read_reply(link: serial.Serial, label: str) -> None:
    print(f"{label}:")
    reply = link.readline().decode("ascii", errors="replace").strip()
    print(reply or "(no response)")


def main() -> None:
    link = serial.serial_for_url(
        PORT,
        baudrate=BAUDRATE,
        timeout=TIMEOUT_SECONDS,
    )
    try:
        link.write(b"ZERO_DEPTH\n")
        time.sleep(1)
        read_reply(link, "Calibration response")

        link.write(b"PRESSURE\n")
        time.sleep(1)
        read_reply(link, "Pressure response")
    finally:
        link.close()


if __name__ == "__main__":
    main()
