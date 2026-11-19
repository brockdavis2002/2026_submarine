# Surface controller launcher

This folder contains the optional surface-Pi startup launcher. The launcher
waits for the onboard Pi's TCP control port, starts the joystick controller,
and opens the camera stream in a normal maximized Chromium window.

The controller itself remains in \u0060controls/joystick/\u0060; this folder contains
only the surface-Pi startup integration and instructions.

## Install on the surface Pi

If the repository is stored at \u0060/home/pi/2026_submarine\u0060, copy the launcher
to the desktop:

\u0060\u0060\u0060bash
chmod +x /home/pi/2026_submarine/rasberry_pi/surface_controller/start_submarine.sh
cp /home/pi/2026_submarine/rasberry_pi/surface_controller/submarine-controls.desktop ~/Desktop/
chmod +x ~/Desktop/submarine-controls.desktop
\u0060\u0060\u0060

If the project is copied elsewhere, edit the \u0060Exec=\u0060 path in the desktop file
to match the actual path. The script also supports the common layout
\u0060/home/pi/controls/joystick\u0060.

Double-click **Start Submarine Controls** and choose **Execute**. The script
waits until \u0060192.168.1.1:3001\u0060 is reachable before starting the controller.
The camera opens at \u0060http://192.168.1.1:8080/?action=stream\u0060.

The camera is intentionally not launched with Chromium kiosk mode. Use the
normal window controls or Alt+F4 to close it.

## Safety

Keep the motor battery disconnected while testing the launcher. The joystick
controller has a startup neutral lock and will not arm until all axes have
been centered for one second. Always keep a physical propulsion-power
disconnect available.
