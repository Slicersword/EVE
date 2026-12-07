## Before M00: choose an installation route

For a fresh build, both routes below start at M00 and use a new `~/eve3` with
empty commissioning and calibration. If that path already exists, stop any old EVE
service or foreground process, then move its folder to a clearly named backup
path with actuator power disconnected. Keep the original calibration and data in
that backup. Use the two installation routes below for the new copy. Keep the
motor supply off. The installer first runs the clone check with temporary state
and simulated hardware. It verifies the packaged 90 original WAVs, the web
routes and authenticated home commands before installing any system packages.
A failure at this point means stop and check that you have the complete Git
checkout or ZIP. A passing check still requires the physical M01–M17 tests.

Target: Raspberry Pi 4, Raspberry Pi OS Desktop 64-bit Bookworm, Python 3.11, a
working desktop login, SSH/PuTTY access and internet. Complete the Before you begin
page first. PuTTY opens a terminal; the desktop must also be running on the Pi for the face.

Keep the Bank B actuator branch off. Substitute your real Pi username/IP and ZIP path.
Labels such as **PuTTY 1** identify the window; they are not shell commands.

### Resume an existing robot

With actuator power off, open the folder from which you normally run EVE and
identify that copy before choosing a guide.

**PuTTY 1**

```bash
if [ -f eve3/runtime.py ]; then
  if [ -e .git ]; then git rev-parse HEAD; else echo 'EVE V3 source without Git history'; fi
elif [ -f EVA_SETUP.py ] || [ -d modules/mega ]; then
  echo 'Earlier EVE_SOURCE build'
else
  echo 'Open the EVE project folder and run this check again'
fi
```

| Installed copy | How to proceed |
|---|---|
| EVE V3 Git checkout | Use the corresponding V3 guide. To update, follow the Git update procedure below. |
| EVE V3 source without Git history | Use the guide shipped in that ZIP. Keep a private backup before installing a newer ZIP in a separate folder. |
| Earlier EVE_SOURCE build | Use that release's guide for the existing installation. To move to V3, preserve the old checkout and its private data, compare the actual wiring and parts with V3, and install V3 in a fresh folder using Route A or B. |

For a move from EVE_SOURCE, start the V3 stage record at M00 and re-establish the
firmware match and physical acceptance. Keep older calibration, configuration and
checklists with their original release. At M04, check all three VL53L0X readings,
the MPU6050 tilt reading and the three digital cliff channels. At M05, verify
stop and stale-link behavior before proceeding to motion.

### Route A — clone the repository on the Pi

**PuTTY 1**

```bash
(
  set -e
  test ! -e "$HOME/eve3" || { echo "An EVE folder already exists. Use Resume an existing robot above."; exit 1; }
  sudo apt-get update
  sudo apt-get install -y git
  git clone https://github.com/Slicersword/EVE.git "$HOME/eve3"
  cd "$HOME/eve3"
  bash scripts/setup_pi.sh
)
```

The clone refuses an occupied destination. Choose a fresh folder instead of
overwriting source or merging unknown files. The installer changes only required
system packages/settings, creates the virtual environment, and installs the AVR
toolchain; it does not upload firmware or start the robot.

Reconnect PuTTY once for the new groups to apply, then continue with M00.

### Route B — transfer GitHub's complete ZIP

Download **Code → Download ZIP** from the repository and save it as `EVE-main.zip`.
This is an alternative to Route A. Transfer it using WinSCP/SFTP, or PSCP installed
with PuTTY. For PSCP, replace the Windows path, username and address below.

**Windows PowerShell**

```powershell
pscp "C:\path\to\EVE-main.zip" PI_USER@PI_IP:EVE-main.zip
```

**PuTTY 1**

```bash
sudo apt-get update && sudo apt-get install -y unzip
```

```bash
bash <<'EVE_INSTALL'
set -euo pipefail
[ ! -e "$HOME/eve3" ] || { echo "STOP: choose a fresh destination; ~/eve3 already exists."; exit 1; }
stage_dir=$(mktemp -d)
trap 'rm -rf "$stage_dir"' EXIT
unzip -q "$HOME/EVE-main.zip" -d "$stage_dir"
[ -f "$stage_dir/EVE-main/eve3/runtime.py" ] || { echo "STOP: expected the complete GitHub ZIP."; exit 1; }
mv "$stage_dir/EVE-main" "$HOME/eve3"
cd "$HOME/eve3"
chmod +x eve scripts/*.sh tools/*.py
bash scripts/setup_pi.sh
EVE_INSTALL
```

Reconnect PuTTY, then continue with M00. ZIP installations have no Git history and
cannot use the automatic fast-forward update helper. Keep a private backup and
replace with a fresh full ZIP when updating.

### Select the Mega port before uploading (M02)

Leave motor power off. Identify the actual device; genuine Mega boards may use
`ttyACM`, while USB-serial clones may use `ttyUSB`. Prefer a persistent by-id path.

```bash
ls -l /dev/serial/by-id/ /dev/ttyUSB* /dev/ttyACM* 2>/dev/null || true
.venv/bin/arduino-cli board list
```

Run this from the project folder. On an older checkout, the CLI may be in PATH
or in `~/bin`. A CH340-based Mega can appear as “Unknown” in the board list.
Compare the list with USB disconnected and connected while motor power is off.
Select the path that appears for your Mega, replacing the example:

```bash
./eve cfg set serial.port /dev/ttyUSB0
```

The flasher and runtime both honor this setting. Reconnect the same Mega USB cable
and verify permissions before repeating an upload.

### How the virtual environment works

The installer creates `.venv` with system-site-packages, so apt-installed Pi drivers
remain available. The EVE launcher selects `.venv/bin/python` automatically; you
do not need to activate it in each PuTTY window. System package/firmware tooling
uses the shell. Run the robot as your normal user, not root.

The installer targets Pi 4 / arm64 / Bookworm and stops early on another platform.
Camera/display packages are installed for the complete reference build even if
those features will be enabled at a later stage. Package installation requires
internet; host tests and the generated documentation work without hardware.

### Packages used on the reference Pi

| Part of the build | Installed by | How to check it |
|---|---|---|
| Pi OS Bookworm desktop, Python 3.11, Picamera2, OpenCV, GPIO Zero, ALSA, eSpeak NG and Chromium | Pi OS package manager at M00. Camera and desktop packages follow the installed Pi OS release. | After reconnecting PuTTY, M00 imports the drivers. M01 checks the actual display, M10 the camera, and M13 both audio directions. |
| Mega USB serial and MPU6050 | Bookworm's pyserial and smbus2 packages | At M02 unplug/reconnect the Mega and check its firmware ID. At M04 tip the supported chassis and observe the tilt reading. |
| Three GY-530 modules | EVE's Python environment installs Blinka 10.4.0, gpiod 2.6.0 and VL53L0X 3.6.19. Blinka uses the v2 GPIO interface on Pi 4. | At M04 the isolation scan identifies each module. The running robot must then report three independent distances. |
| Mega firmware | Arduino CLI 1.6.0 in the EVE environment, Arduino AVR Boards 1.8.8 | M02 compiles and uploads from the Pi over USB and checks the running firmware. |
| Local speech recognition | M13 builds whisper.cpp v1.9.6 and verifies the SHA-256 of the multilingual tiny model. | Speak a short phrase in each language and check recognition and response time in your room. |

Use the M00 installer to repair a partial installation in a known V3 checkout.
Keep EVE stopped and actuator power off. Reconnect PuTTY before the M00 driver
check. On an existing robot, keep your private settings and recorded stages.
An interrupted M13 model download can be retried with the same M13 command.

[Arduino CLI releases](https://github.com/arduino/arduino-cli/releases) ·
[Arduino AVR Boards](https://github.com/arduino/ArduinoCore-avr/releases) ·
[Blinka Pi backend requirements](https://github.com/adafruit/Adafruit_Blinka/blob/10.4.0/src/adafruit_blinka/platform_dependencies.json) ·
[VL53L0X driver](https://pypi.org/project/adafruit-circuitpython-vl53l0x/) ·
[whisper.cpp releases](https://github.com/ggml-org/whisper.cpp/releases) ·
[model checksum](https://huggingface.co/ggerganov/whisper.cpp/blob/main/ggml-tiny.bin).
