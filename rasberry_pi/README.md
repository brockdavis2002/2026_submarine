# Raspberry Pi subsystem

The project uses two Raspberry Pis:

1. **Onboard Pi** — forwards Ethernet/TCP data to the ESP32 UART and hosts
   the camera stream.
2. **Surface Pi** — reads the USB joystick, sends the control heartbeat over
   Ethernet, and displays the camera stream.

The onboard Pi is a transparent bridge. It does not reinterpret motor,
ballast, light, or pressure commands.

## System layout

\u0060\u0060\u0060text
USB joystick
    │
    ▼
Surface Pi: 192.168.1.2
    │ direct Ethernet cable
    ▼
Onboard Pi: 192.168.1.1
    ├── TCP port 3001 → /dev/serial0 at 9600 8N1
    └── HTTP port 8080 → MJPG camera stream
         │
         ▼
ESP32 UART2: GPIO16 RX2, GPIO17 TX2
\u0060\u0060\u0060

The direct Ethernet link does not use DHCP. The onboard Pi must use
192.168.1.1/24, and the surface Pi must use 192.168.1.2/24. Leave the
gateway and DNS fields blank for this isolated control link.

## Onboard Pi-to-ESP32 wiring

| Onboard Pi signal | ESP32 connection | Purpose |
|---|---|---|
| Pi TXD, physical pin 8 / GPIO14 | ESP32 GPIO16 / RX2 | Commands to ESP32 |
| Pi RXD, physical pin 10 / GPIO15 | ESP32 GPIO17 / TX2 | Telemetry from ESP32 |
| Pi GND, physical pin 6 | ESP32 GND | Common UART reference |

The UART is **9600 baud, 8 data bits, no parity, 1 stop bit (9600 8N1)**.
TX and RX are crossed by function. Do not connect the Pi 5 V rail to an ESP32
UART signal or use the Pi 5 V rail as the ESP32 power supply during operation.
Power the ESP32 from a separate regulated supply and connect the grounds.

The ESP32 USB serial connection remains a 115200-baud debug/programming
connection. The normal command input is ESP32 Serial2 on GPIO16/17.

## Onboard static Ethernet address

Find the wired connection name:

\u0060\u0060\u0060bash
nmcli connection show
\u0060\u0060\u0060

Configure the onboard Pi. Use the exact connection name shown by the command;
the default is usually Wired connection 1:

\u0060\u0060\u0060bash
sudo nmcli connection modify "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.1/24 ipv4.never-default yes
sudo nmcli connection up "Wired connection 1"
\u0060\u0060\u0060

Verify:

\u0060\u0060\u0060bash
ip -4 addr show eth0
\u0060\u0060\u0060

The output should contain 192.168.1.1/24. This configuration persists across
reboots.

## ser2net Ethernet-to-UART bridge

Install ser2net if necessary:

\u0060\u0060\u0060bash
sudo apt update
sudo apt install -y ser2net
\u0060\u0060\u0060

Copy the example configuration from this repository to the system location:

\u0060\u0060\u0060bash
sudo cp network/ser2net.yaml /etc/ser2net.yaml
sudo systemctl enable ser2net
sudo systemctl restart ser2net
\u0060\u0060\u0060

Check the service and listening port:

\u0060\u0060\u0060bash
sudo systemctl status ser2net --no-pager
sudo ss -ltnp | grep 3001
\u0060\u0060\u0060

The active control connection is TCP port 3001 to /dev/serial0 at 9600 8N1.
The example file also contains an optional TCP 3000 connection for a USB
serial device. It is not required for the ESP32 UART2 link and may be removed
if /dev/ttyUSB0 is not present.

Test the local UART directly, with ser2net temporarily stopped:

\u0060\u0060\u0060bash
sudo systemctl stop ser2net
sudo minicom -D /dev/serial0 -b 9600
\u0060\u0060\u0060

Send STATUS or PRESSURE followed by Enter. Exit Minicom with Ctrl+A, then X,
and restart ser2net:

\u0060\u0060\u0060bash
sudo systemctl start ser2net
\u0060\u0060\u0060

## Surface Pi setup

The surface Pi needs Raspberry Pi OS, a USB joystick, and an Ethernet cable to
the onboard Pi. Set its wired address to 192.168.1.2/24 with no gateway:

\u0060\u0060\u0060bash
nmcli connection show
sudo nmcli connection modify "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.2/24 ipv4.never-default yes
sudo nmcli connection up "Wired connection 1"
\u0060\u0060\u0060

Wi-Fi may remain enabled if it uses a different subnet. The Ethernet
connection should remain the route for 192.168.1.1.

Copy the project to the surface Pi, then install the controller:

\u0060\u0060\u0060bash
cd ~/controls/joystick
sudo apt update
sudo apt install -y python3-venv python3-pip python3-pygame python3-serial python3-yaml netcat-openbsd
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
\u0060\u0060\u0060

The joystick configuration must contain:

\u0060\u0060\u0060yaml
serial:
  port: "socket://192.168.1.1:3001"
\u0060\u0060\u0060

Test the link:

\u0060\u0060\u0060bash
ping 192.168.1.1
nc -vz 192.168.1.1 3001
\u0060\u0060\u0060

Start the controller:

\u0060\u0060\u0060bash
python src/joystick/main.py
\u0060\u0060\u0060

The controller has a startup safety lock. It sends neutral commands until all
joystick axes are centered for one second, then logs controller ARMED. Keep
the motor battery disconnected while confirming this behavior.

## Surface controller launcher

The reusable launcher files are in surface_controller/:

- start_submarine.sh waits for the onboard control port, starts the joystick
  controller, and opens the camera stream.
- submarine-controls.desktop is a desktop shortcut template.

The launcher deliberately uses a normal maximized Chromium window rather than
kiosk mode so the operator can switch windows and close the camera.

Copy the launcher to the surface Pi desktop after adjusting the project path
if needed:

\u0060\u0060\u0060bash
chmod +x surface_controller/start_submarine.sh
cp surface_controller/submarine-controls.desktop ~/Desktop/
chmod +x ~/Desktop/submarine-controls.desktop
\u0060\u0060\u0060

The onboard services should be enabled separately:

\u0060\u0060\u0060bash
sudo systemctl enable ser2net
sudo systemctl enable mjpg-streamer
\u0060\u0060\u0060

## Camera stream

The onboard MJPG-streamer service normally serves:

\u0060\u0060\u0060text
http://192.168.1.1:8080/
\u0060\u0060\u0060

The direct stream URL is:

\u0060\u0060\u0060text
http://192.168.1.1:8080/?action=stream
\u0060\u0060\u0060

The camera stream uses port 8080, while the control bridge uses port 3001.
They can operate simultaneously.

## Control and failsafe behavior

The surface controller sends a complete four-motor heartbeat packet at 10 Hz:

\u0060\u0060\u0060text
M1:0.000,M2:0.000,M3:0.000,M4:0.000,PUMP:0,SOL:0
\u0060\u0060\u0060

If the ESP32 receives no valid control heartbeat for more than 500 ms, it
sends all ESCs to neutral, opens the ballast valve, and runs the pump in the
empty direction for eight seconds. The pump and valve then stop.

Test the failsafe with propellers removed and the pump/valve safely isolated.
Do not rely on the network connection as the only emergency cutoff; use a
properly rated physical propulsion-power disconnect.

## Troubleshooting

If the surface controller reports a timeout:

\u0060\u0060\u0060bash
ping 192.168.1.1
nc -vz 192.168.1.1 3001
\u0060\u0060\u0060

On the onboard Pi:

\u0060\u0060\u0060bash
sudo systemctl status ser2net --no-pager
sudo ss -ltnp | grep 3001
ip -4 addr show eth0
\u0060\u0060\u0060

If NetworkManager reports DHCP failures, the wired connection is still set to
DHCP. Configure the static address above; a direct Pi-to-Pi link has no DHCP
server.

## Retained legacy files

The files under src/actuators/ and the PCA9685 configuration are retained for
bench testing and possible future actuators. They are not part of the current
ESP32 four-ESC control path.
