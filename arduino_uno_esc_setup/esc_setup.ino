/*
 * Blue Robotics Basic ESC test utility for Arduino Uno
 *
 * This sketch tests ONE ESC at a time before it is connected to the ESP32.
 * The Blue Robotics Basic ESC is bidirectional by default and uses:
 *
 *   1100 us = maximum reverse
 *   1500 us = neutral / stop
 *   1900 us = maximum forward
 *
 * SAFETY: Remove the propeller, secure the motor, and keep the battery
 * disconnected until the sketch is loaded and the motor is safe.
 */

#include <Servo.h>

Servo esc;

// Connect the ESC signal wire to Arduino Uno D9.
const uint8_t ESC_SIGNAL_PIN = 9;

const uint16_t ESC_REVERSE_US = 1100;
const uint16_t ESC_NEUTRAL_US = 1500;
const uint16_t ESC_FORWARD_US = 1900;

void sendPulse(uint16_t microseconds) {
  esc.writeMicroseconds(microseconds);
  Serial.print(F("Sent "));
  Serial.print(microseconds);
  Serial.println(F(" us"));
}

void printMenu() {
  Serial.println();
  Serial.println(F("Commands:"));
  Serial.println(F("  n = neutral / stop (1500 us)"));
  Serial.println(F("  r = low-speed reverse test (1400 us)"));
  Serial.println(F("  f = low-speed forward test (1600 us)"));
  Serial.println(F("  x = emergency neutral"));
  Serial.println(F("  + = increase test output by 25 us"));
  Serial.println(F("  - = decrease test output by 25 us"));
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  esc.attach(ESC_SIGNAL_PIN, ESC_REVERSE_US, ESC_FORWARD_US);
  esc.writeMicroseconds(ESC_NEUTRAL_US);

  Serial.println(F("Blue Robotics Basic ESC Test Utility"));
  Serial.println(F("Uno D9 -> ESC signal; Uno GND -> ESC signal ground."));
  Serial.println(F("Connect the ESC battery only after the motor is secured."));
  Serial.println(F("The Basic ESC is bidirectional by default; no ZTW programming step is needed."));
  Serial.println(F("Serial Monitor: 115200 baud, newline enabled."));
  printMenu();
}

void loop() {
  if (Serial.available() == 0) {
    return;
  }

  char command = Serial.read();
  if (command == '\n' || command == '\r' || command == ' ') {
    return;
  }

  if (command >= 'A' && command <= 'Z') {
    command = command - 'A' + 'a';
  }

  static uint16_t testPulse = ESC_NEUTRAL_US;

  switch (command) {
    case 'n':
    case 'x':
      testPulse = ESC_NEUTRAL_US;
      sendPulse(testPulse);
      break;

    case 'r':
      testPulse = 1400;
      sendPulse(testPulse);
      break;

    case 'f':
      testPulse = 1600;
      sendPulse(testPulse);
      break;

    case '+':
      testPulse = (testPulse + 25 > ESC_FORWARD_US) ? ESC_FORWARD_US : testPulse + 25;
      sendPulse(testPulse);
      break;

    case '-':
      testPulse = (testPulse < ESC_REVERSE_US + 25) ? ESC_REVERSE_US : testPulse - 25;
      sendPulse(testPulse);
      break;

    default:
      Serial.println(F("Unknown command."));
      printMenu();
      break;
  }
}
