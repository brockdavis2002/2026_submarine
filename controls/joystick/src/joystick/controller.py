"""Controller module for managing joystick input and serial output."""

import logging
import time
from pathlib import Path
from typing import Any

import yaml

from joystick.comms.serial_link import (
    LightCommand,
    PressureCommand,
    SerialLink,
    ZeroDepthCommand,
)
from joystick.mapping import AxisConfig, AxisMapper
from joystick.reader import JoystickReader


logger = logging.getLogger(__name__)


class JoystickController:
    """Coordinate joystick input, motor mixing, and serial output."""

    def __init__(self, config_path: str | Path):
        self.config = self._load_config(config_path)

        joystick_index = self.config["joystick"]["device_index"]
        self.reader = JoystickReader(joystick_index)

        serial_config = self.config["serial"]
        self.serial_link = SerialLink(
            port=serial_config["port"],
            baudrate=serial_config["baudrate"],
            timeout=serial_config.get("timeout", 0.1),
        )

        axis_configs = [
            AxisConfig.from_dict(axis_data)
            for axis_data in self.config.get("axes", [])
        ]
        self.axis_mapper = AxisMapper(axis_configs)
        self.motor_mixing = self._load_motor_mixing()

        self.button_states = {
            button["name"]: False
            for button in self.config.get("buttons", [])
        }
        self.light_state = False
        self.solenoid_override_state = False

        self.send_rate_hz = serial_config.get("send_rate_hz", 30)
        self.period = 1.0 / self.send_rate_hz

        # Do not allow a controller startup state to command a motor. The
        # joystick must remain centered for one second before arming.
        self.armed = False
        self.neutral_cycles = 0
        self.neutral_required = int(self.send_rate_hz * 1.0)

        logger.info("Controller initialized with %d axes", len(axis_configs))
        logger.info("Update rate: %s Hz", self.send_rate_hz)
        logger.warning("Startup safety lock active: center joystick to arm")

    def _load_config(self, config_path: str | Path) -> dict[str, Any]:
        """Load the YAML configuration file."""
        with open(config_path, "r", encoding="utf-8") as file:
            config = yaml.safe_load(file)
        logger.info("Loaded configuration from %s", config_path)
        return config

    def _load_motor_mixing(self) -> dict[str, dict[str, float]]:
        """Load and validate the four-motor mixing matrix."""
        mixing = self.config.get("motor_mixing")
        if not isinstance(mixing, dict):
            raise ValueError(
                "config.yaml must define motor_mixing for M1, M2, M3, and M4"
            )

        result: dict[str, dict[str, float]] = {}
        for motor_id in ("M1", "M2", "M3", "M4"):
            coefficients = mixing.get(motor_id)
            if not isinstance(coefficients, dict):
                raise ValueError(f"motor_mixing.{motor_id} must be a mapping")
            result[motor_id] = {
                str(axis_name): float(coefficient)
                for axis_name, coefficient in coefficients.items()
            }
        return result

    def run(self) -> None:
        """Run the main joystick control loop."""
        logger.info("Starting control loop. Press Ctrl+C to exit.")

        try:
            while True:
                state = self.reader.read()
                mapped_values = self.axis_mapper.process_axes(state.axes)

                # Hold every output neutral until every axis is close to center
                # for one second. This prevents startup axis glitches from
                # commanding a motor at full output.
                joystick_centered = all(
                    abs(axis_value) <= 0.12 for axis_value in state.axes
                )

                if not self.armed:
                    if joystick_centered:
                        self.neutral_cycles += 1
                    else:
                        self.neutral_cycles = 0

                    if self.neutral_cycles >= self.neutral_required:
                        self.armed = True
                        logger.warning("Joystick centered; controller ARMED")
                    else:
                        self._send_neutral_packet()
                        time.sleep(self.period)
                        continue

                self._process_buttons(state.buttons)
                self._send_control_packet(mapped_values)
                time.sleep(self.period)

        except KeyboardInterrupt:
            logger.info("Control loop interrupted")
        finally:
            self.cleanup()

    def _send_neutral_packet(self) -> None:
        """Send a neutral motor and ballast heartbeat packet."""
        self.serial_link.send_control_packet(
            {"M1": 0.0, "M2": 0.0, "M3": 0.0, "M4": 0.0},
            pump_direction="STOP",
            solenoid_override=False,
        )

    def _mix_motor_outputs(
        self, mapped_values: dict[str, float]
    ) -> dict[str, float]:
        """Mix joystick values into normalized motor outputs."""
        outputs: dict[str, float] = {}
        for motor_id, coefficients in self.motor_mixing.items():
            outputs[motor_id] = sum(
                (mapped_values.get(axis_name, 0.0) / 100.0) * coefficient
                for axis_name, coefficient in coefficients.items()
            )

        maximum = max((abs(value) for value in outputs.values()), default=0.0)
        if maximum > 1.0:
            outputs = {
                motor_id: value / maximum
                for motor_id, value in outputs.items()
            }
        return outputs

    @staticmethod
    def _pump_direction(value: float) -> str:
        """Convert the pump axis value into a pump command."""
        if value > 0:
            return "FILL"
        if value < 0:
            return "EMPTY"
        return "STOP"

    def _send_control_packet(self, mapped_values: dict[str, float]) -> None:
        """Send motor, ballast, and heartbeat data."""
        self.serial_link.send_control_packet(
            self._mix_motor_outputs(mapped_values),
            pump_direction=self._pump_direction(
                mapped_values.get("pump", 0.0)
            ),
            solenoid_override=self.solenoid_override_state,
        )

    def _process_buttons(self, buttons: list[int]) -> None:
        """Process configured button commands on rising edges."""
        for button_config in self.config.get("buttons", []):
            name = button_config["name"]
            index = button_config["button_index"]
            command = button_config["command"]

            if index >= len(buttons):
                logger.warning("Configured button %s is unavailable", index)
                continue

            pressed = buttons[index]
            if pressed and not self.button_states[name]:
                if command == "TOGGLE_LIGHT":
                    self.light_state = not self.light_state
                    self.serial_link.send_command(
                        LightCommand(self.light_state)
                    )
                    logger.info(
                        "[Button: %s] Light toggled to %s",
                        name,
                        "ON" if self.light_state else "OFF",
                    )
                elif command == "PRESSURE":
                    self.serial_link.send_command(PressureCommand())
                    logger.info(
                        "[Button: %s] Pressure read command sent", name
                    )
                elif command == "ZERO_DEPTH":
                    self.serial_link.send_command(ZeroDepthCommand())
                    logger.info(
                        "[Button: %s] Surface depth reference calibration sent",
                        name,
                    )
                elif command == "SOLENOID_OVERRIDE":
                    self.solenoid_override_state = (
                        not self.solenoid_override_state
                    )
                    logger.info(
                        "[Button: %s] Manual solenoid override toggled to %s",
                        name,
                        (
                            "OPEN"
                            if self.solenoid_override_state
                            else "CLOSED"
                        ),
                    )

            self.button_states[name] = pressed

    def cleanup(self) -> None:
        """Send a final neutral packet and close the serial link."""
        logger.info("Cleaning up...")
        try:
            self._send_neutral_packet()
        except Exception as error:  # noqa: BLE001 - cleanup must continue
            logger.warning("Could not send final neutral packet: %s", error)
        self.serial_link.close()
        logger.info("Shutdown complete")
