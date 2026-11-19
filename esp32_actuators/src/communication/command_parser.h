#pragma once

#include <stdint.h>

#include "managers/device_manager.h"

/**
 * Serial command parser for UART2 communication (Raspberry Pi to ESP32)
 * Parses commands and routes them to appropriate devices/pins
 * 
 * Command format:
 * M1:<val>,M2:<val>,M3:<val>,M4:<val>,PUMP:<dir>,SOL:<state>  - 4-Thruster & Ballast packet
 * LIGHT,<state>                                             - Toggle underwater LED lights
 * PRESSURE                                                  - Read MS5837 depth/pressure sensor
 * ZERO_DEPTH                                                - Store current pressure as surface reference
 * STATUS                                                    - Print status of all devices
 * STOP_ALL                                                  - Emergency stop all devices
 */
class CommandParser {
public:
    /**
     * Process incoming serial data
     * Call this regularly from main loop
     */
    static void update();

    /**
     * Get parsed command result
     */
    static bool getLastResult();

    /**
     * Get last error message
     */
    static const char* getLastError();

private:
    static constexpr size_t COMMAND_BUFFER_SIZE = 256;
    static char command_buffer_[COMMAND_BUFFER_SIZE];
    static size_t buffer_pos_;
    static bool last_result_;
    static char error_msg_[128];
    static uint32_t last_motion_packet_ms_;
    static int8_t pump_direction_;
    static bool solenoid_override_;
    static bool failsafe_active_;
    static bool emergency_ballast_active_;
    static uint32_t emergency_ballast_started_ms_;

    static constexpr uint32_t COMMAND_TIMEOUT_MS = 500;
    static constexpr uint32_t EMERGENCY_BALLAST_DURATION_MS = 8000;

    /**
     * Parse and execute a complete command string
     */
    static bool parseAndExecute(const char* cmd_str);

    /** Stop all outputs after a lost control heartbeat. */
    static void stopOutputs();

    /** Start the automatic ballast-emptying sequence after heartbeat loss. */
    static void startEmergencyBallast();

    /** Finish the automatic ballast-emptying sequence after eight seconds. */
    static void updateEmergencyBallast();

    /**
     * Helper to trim whitespace
     */
    static char* trimWhitespace(char* str);
};
