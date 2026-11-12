#!/usr/bin/env bash
set -euo pipefail

# Change this path if the joystick folder is stored elsewhere.
JOYSTICK_DIR=/home/pi/controls/joystick
SUB_PI=192.168.1.1
CONTROL_PORT=3001
CAMERA_URL=http://192.168.1.1:8080/?action=stream

if [ ! -d "$JOYSTICK_DIR" ]; then
    echo "Could not find $JOYSTICK_DIR"
    exit 1
fi

PYTHON="$JOYSTICK_DIR/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    PYTHON=python3
fi

echo "Waiting for $SUB_PI:$CONTROL_PORT..."
while ! nc -z -w 1 "$SUB_PI" "$CONTROL_PORT"; do
    sleep 1
done

echo "Starting joystick controller from $JOYSTICK_DIR..."
lxterminal --title="Submarine Controller" -e bash -lc "cd '$JOYSTICK_DIR' && '$PYTHON' src/joystick/main.py; exec bash" &

sleep 3

echo "Opening camera stream..."
chromium --start-maximized --app="$CAMERA_URL" &
