from joystick.comms.serial_link import ControlPacketCommand


def main() -> None:
    """Print a neutral packet for a safe protocol smoke test."""
    packet = ControlPacketCommand(
        {"M1": 0.0, "M2": 0.0, "M3": 0.0, "M4": 0.0},
        pump_direction="STOP",
        solenoid_override=False,
    )
    print(packet.to_message(), end="")


if __name__ == "__main__":
    main()

