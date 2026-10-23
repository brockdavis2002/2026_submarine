"""Controller module for managing joystick input and serial output."""
import logging
import time
from pathlib import Path
from typing import Any

import yaml

from joystick.reader import JoystickReader
from joystick.mapping import AxisConfig, AxisMapper
from joystick.comms.serial_link import (
    SerialLink,
    LightCommand,
    PressureCommand,
)


logger = logging.getLogger(__name__)


class JoystickController:
    """Main controller that coordinates joystick reading and serial communication."""
    
    def __init__(self, config_path: str | Path):
        """
        Initialize the controller with a configuration file.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        self.config = self._load_config(config_path)
        
        # Initialize joystick reader
        joystick_index = self.config["joystick"]["device_index"]
        self.reader = JoystickReader(joystick_index)
        
        # Initialize serial communication
        serial_config = self.config["serial"]
        self.serial_link = SerialLink(
            port=serial_config["port"],
            baudrate=serial_config["baudrate"],
            timeout=serial_config.get("timeout", 0.1),
        )
        
        # Initialize axis mapper
        axis_configs = [
            AxisConfig.from_dict(axis_data)
            for axis_data in self.config.get("axes", [])
        ]
        self.axis_mapper = AxisMapper(axis_configs)
        self.motor_mixing = self._load_motor_mixing()
        
        # Initialize button states and auxiliary states
        self.button_states = {button['name']: False for button in self.config.get('buttons', [])}
        self.light_state = False  # Track light state
        self.solenoid_override_state = False  # Track manual solenoid override state
        
        # Control loop settings
        self.send_rate_hz = serial_config.get("send_rate_hz", 30)
        self.period = 1.0 / self.send_rate_hz
        
        logger.info(f"Controller initialized with {len(axis_configs)} axes")
        logger.info(f"Update rate: {self.send_rate_hz} Hz")

    def _load_motor_mixing(self) -> dict[str, dict[str, float]]:
        """Load and validate the four-motor mixing matrix from YAML."""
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
    
    def _load_config(self, config_path: str | Path) -> dict[str, Any]:
        """Load configuration from YAML file."""
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        logger.info(f"Loaded configuration from {config_path}")
        return config
    
    def run(self) -> None:
        """Run the main control loop."""
        logger.info("Starting control loop. Press Ctrl+C to exit.")
        
        try:
            while True:
                # Read joystick state
                state = self.reader.read()
                
                # Process all configured axes and button edge events.
                mapped_values = self.axis_mapper.process_axes(state.axes)
                self._process_buttons(state.buttons)
                
                # Send a complete packet every cycle. Besides keeping all four
                # motors synchronized, this is the heartbeat used by the ESP32
                # communication-loss failsafe.
                self._send_control_packet(mapped_values)
                
                time.sleep(self.period)
                
        except KeyboardInterrupt:
            logger.info("Control loop interrupted")
        finally:
            self.cleanup()
    
    def _mix_motor_outputs(self, mapped_values: dict[str, float]) -> dict[str, float]:
        """Mix joystick axes into normalized M1-M4 outputs."""
        outputs: dict[str, float] = {}
        for motor_id, coefficients in self.motor_mixing.items():
            outputs[motor_id] = sum(
                (mapped_values.get(axis_name, 0.0) / 100.0) * coefficient
                for axis_name, coefficient in coefficients.items()
            )

        # Preserve the requested direction while preventing any motor from
        # exceeding the ESP32's normalized [-1, 1] range.
        maximum = max((abs(value) for value in outputs.values()), default=0.0)
        if maximum > 1.0:
            outputs = {
                motor_id: value / maximum
                for motor_id, value in outputs.items()
            }
        return outputs

    @staticmethod
    def _pump_direction(value: float) -> str:
        if value > 0:
            return "FILL"
        if value < 0:
            return "EMPTY"
        return "STOP"

    def _send_control_packet(self, mapped_values: dict[str, float]) -> None:
        """Send the four-motor, pump, and solenoid heartbeat packet."""
        motor_values = self._mix_motor_outputs(mapped_values)
        pump_direction = self._pump_direction(mapped_values.get("pump", 0.0))
        self.serial_link.send_control_packet(
            motor_values,
            pump_direction=pump_direction,
            solenoid_override=self.solenoid_override_state,
        )
    
    def _process_buttons(self, buttons: list[int]) -> None:
        """Process button presses and execute associated commands."""
        for button_config in self.config.get("buttons", []):
            name = button_config["name"]
            index = button_config["button_index"]
            command = button_config["command"]

            if index >= len(buttons):
                logger.warning(
                    "Configured button %s is unavailable on this joystick",
                    index,
                )
                continue

            if buttons[index] and not self.button_states[name]:
                if command == "TOGGLE_LIGHT":
                    self.light_state = not self.light_state
                    light_command = LightCommand(self.light_state)
                    self.serial_link.send_command(light_command)
                    logger.info(f"[Button: {name}] Light toggled to {'ON' if self.light_state else 'OFF'}")

                elif command == "PRESSURE":
                    pressure_command = PressureCommand()
                    self.serial_link.send_command(pressure_command)
                    logger.info(f"[Button: {name}] Pressure read command sent")

                elif command == "SOLENOID_OVERRIDE":
                    self.solenoid_override_state = not self.solenoid_override_state
                    logger.info(f"[Button: {name}] Manual Solenoid Override toggled to {'OPEN' if self.solenoid_override_state else 'CLOSED'}")

            self.button_states[name] = buttons[index]

    def cleanup(self) -> None:
        """Clean up resources when shutting down."""
        logger.info("Cleaning up...")
        self.serial_link.close()
        logger.info("Shutdown complete")
