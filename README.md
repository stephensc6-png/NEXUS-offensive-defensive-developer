<p align="center">
  <img src="assets/nexus-dragon.webp"
       alt="Nexus OS Dragon"
       width="240">
</p>

<h1 align="center">NEXUS OS</h1>

<p align="center">
  Raspberry Pi Engineering & E-Ink Project
</p>
<h1 align="center">NEXUS OS</h1>
# Nexus OS — Waveshare 2.13-inch E-Paper HAT V4

A practical setup guide for connecting a **Waveshare 2.13-inch E-Paper HAT V4** to a **Raspberry Pi Zero 2 W** and adding it to the Nexus OS web interface.

> This guide reflects a working build using Raspberry Pi OS, the Waveshare `epd2in13_V4` Python driver, and a Flask-based Nexus OS installation. It is a community project guide, not an official Waveshare or Raspberry Pi publication.

## Contents

- [Hardware and safety](#hardware-and-safety)
- [Attach the HAT](#attach-the-hat)
- [Enable SPI](#enable-spi)
- [Install dependencies and Waveshare examples](#install-dependencies-and-waveshare-examples)
- [Run the V4 display test](#run-the-v4-display-test)
- [Add the display to Nexus OS](#add-the-display-to-nexus-os)
- [E-Ink API endpoints](#e-ink-api-endpoints)
- [Troubleshooting](#troubleshooting)
- [Publish this guide with GitHub Pages](#publish-this-guide-with-github-pages)
- [References](#references)

## Hardware and safety

You need:

- Raspberry Pi Zero 2 W with a 40-pin GPIO header.
- Waveshare 2.13-inch E-Paper HAT **V4**.
- microSD card with Raspberry Pi OS and Nexus OS installed.
- Wi-Fi and SSH access for setup.

**Power safety:** Shut down the Pi and disconnect its power before attaching or removing the HAT. Align the HAT with the 40-pin header and press it on evenly. Never force it. Do not attach or remove the HAT while the Pi is powered.

This guide assumes the HAT version that plugs directly into the 40-pin GPIO header. If you have a bare display with jumper wires, use the pinout in the exact product revision's documentation instead of assuming the HAT wiring.

## Attach the HAT

1. Connect to the Pi over SSH and shut it down:

   ```bash
   sudo poweroff
   ```

2. Wait until it has fully powered off and disconnect USB power.
3. Align the HAT with the Pi's 40-pin GPIO header and press it on evenly.
4. Reconnect power and SSH into the Pi.

## Enable SPI

The display communicates over SPI. From SSH, run:

```bash
sudo raspi-config
```

Choose **Interface Options → SPI → Yes**. Select **Finish** (use Tab or the arrow keys to highlight it), then reboot if prompted.

Confirm that the SPI device nodes exist:

```bash
ls -l /dev/spidev*
```

A typical result includes:

```text
/dev/spidev0.0  /dev/spidev0.1
```

If no `/dev/spidev*` devices appear, confirm SPI is enabled and reboot.

## Install dependencies and Waveshare examples

Update packages and install the Python dependencies used by the example:

```bash
sudo apt update
sudo apt install -y git python3-pip python3-venv python3-spidev python3-pil
```

Clone the official Waveshare example repository:

```bash
cd ~
git clone https://github.com/waveshareteam/e-Paper.git
```

The Raspberry Pi Python examples are under:

```text
~/e-Paper/RaspberryPi_JetsonNano/python/
```

List the 2.13-inch examples:

```bash
find ~/e-Paper/RaspberryPi_JetsonNano/python/examples -iname '*2in13*'
```

For the 2.13-inch V4 HAT, the tested example in this build is:

```text
~/e-Paper/RaspberryPi_JetsonNano/python/examples/epd_2in13_V4_test.py
```

Use the V4-specific example, not a generic 2.13-inch example or a V2/V3 driver. Waveshare may revise its repository, so check the current vendor README if paths change.

## Run the V4 display test

Run the V4 test:

```bash
cd ~/e-Paper/RaspberryPi_JetsonNano/python/examples
sudo python3 epd_2in13_V4_test.py
```

The display should refresh and show the test pattern. The screen may flash during refresh; that is normal for e-paper. Wait for the script to finish and return to the shell prompt. If it appears stuck after the screen stops changing, press `Ctrl+C` once.

Check that the driver can be imported by the normal account:

```bash
sudo -u nexusadmin /usr/bin/python3 -c "import sys; sys.path.append('/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib'); from waveshare_epd import epd2in13_V4; print('WAVESHARE V4 DRIVER OK')"
```

Expected output:

```text
WAVESHARE V4 DRIVER OK
```

## Add the display to Nexus OS

The Nexus integration in this build uses these paths:

| Item | Path |
|---|---|
| Waveshare Python library | `/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib` |
| V4 driver module | `/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd2in13_V4.py` |
| Dragon bitmap | `/home/nexusadmin/nexus_dragon.bmp` |
| Nexus display helper | `/opt/nexus-os/eink_display.py` |
| Nexus Flask app | `/opt/nexus-os/app.py` |

The display helper imports the driver like this:

```python
import sys
sys.path.append('/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib')
from waveshare_epd import epd2in13_V4
```

The helper uses the V4 display driver to draw a dragon image, a system dashboard, or a short text message. The Nexus web app exposes authenticated status and action routes under `/api/eink/`.

### Check SPI permissions

Check the SPI device and account group membership:

```bash
ls -l /dev/spidev0.0
id nexusadmin
```

The `nexusadmin` account needs read/write access to the SPI device. On this Raspberry Pi OS setup, the device belongs to the `spi` group. Add the account to that group if required:

```bash
sudo usermod -aG spi nexusadmin
```

Log out and back in (or reboot) for a new group membership to apply to existing sessions and services.

### Allow the Nexus service to read the driver and image

This build's `nexus.service` uses systemd filesystem protection. If it has `ProtectHome=yes`, systemd hides `/home` from the service, even though the files exist and are readable from an SSH shell. To allow **read-only** access to the Waveshare library and image under `/home`, create a service drop-in:

```bash
sudo mkdir -p /etc/systemd/system/nexus.service.d
sudo tee /etc/systemd/system/nexus.service.d/10-eink.conf <<'SERVICE_CONFIG'
[Service]
ProtectHome=read-only
SERVICE_CONFIG
```

The display helper writes its remembered display state under `/opt/nexus-os`, not inside `/home`. Keep the service's existing `ProtectSystem` and `ReadWritePaths` settings; do not remove other service security settings just to make the display work.

Reload systemd and restart Nexus:

```bash
sudo systemctl daemon-reload
sudo systemctl restart nexus
```

### Check the E-Ink status endpoint

Log in to the Nexus web interface first. The API is protected by the same login session, so opening it in a browser that is not logged in will redirect to `/login`.

Open this URL on a device logged into Nexus (replace the IP address if your Pi's address differs):

```text
http://192.168.1.221:8080/api/eink/status
```

A ready system should report values equivalent to:

```json
{
  "device": "/dev/spidev0.0",
  "device_access": true,
  "device_exists": true,
  "dragon_exists": true,
  "driver_exists": true,
  "ready": true
}
```

The IP address above is an example from the development setup; find the current Pi address with:

```bash
hostname -I
```

After the status endpoint reports `ready: true`, open the Nexus web interface at `http://PI-IP:8080` and use its **E-INK** tab. The available actions in this build are:

- **Show Dragon** — displays `/home/nexusadmin/nexus_dragon.bmp`.
- **Live Dashboard** — displays IP address, CPU temperature, RAM use, and Nexus service state.
- **Custom Text** — sends a short text message to the display.
- **Refresh** — redraws the last saved display action.

The Waveshare display can only show one image at a time. Do not run multiple programs that control the e-paper panel simultaneously; the Nexus display helper uses a lock file to prevent overlapping refreshes.

## E-Ink API endpoints

These endpoints require an authenticated Nexus session:

- `GET /api/eink/status` — reports the SPI device, driver, and dragon-image checks.
- `POST /api/eink/action` — requests an e-paper action.

Example action body for a logged-in browser session:

```json
{"action":"dragon"}
```

Other supported action names are `dashboard`, `text`, and `refresh`. For a text action, include a `text` field; the application limits messages to 140 characters. The web interface is the recommended way to use these actions because it already handles the login session.

## Troubleshooting

### `Waveshare V4 driver missing` in the web interface

First verify the file and Python import from SSH:

```bash
ls -l /home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd2in13_V4.py
sudo -u nexusadmin /usr/bin/python3 -c "import sys; sys.path.append('/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib'); from waveshare_epd import epd2in13_V4; print('WAVESHARE V4 DRIVER OK')"
```

If the import succeeds but the Nexus API still reports `driver_exists: false`, check `ProtectHome` on the service:

```bash
sudo systemctl show nexus -p ProtectHome -p InaccessiblePaths -p RootDirectory
```

If `ProtectHome=yes`, apply the read-only `ProtectHome=read-only` drop-in described above, then restart the service.

### `dragon_exists` is false

Confirm that the bitmap is exactly at the configured path:

```bash
ls -l /home/nexusadmin/nexus_dragon.bmp
```

If you stored it elsewhere, either copy it to that path or update `EINK_DRAGON` in `/opt/nexus-os/app.py` and `DRAGON_PATH` in `/opt/nexus-os/eink_display.py` to match.

### SPI device is missing

Enable SPI with `sudo raspi-config`, reboot, and check `ls -l /dev/spidev*` again.

### API redirects to `/login`

This is expected when the API is opened without a logged-in Nexus browser session. Open the Nexus home page, sign in, then visit the status endpoint in the same browser.

### Display stays blank or shows an old image

Recheck that the HAT is seated correctly, SPI is enabled, and the V4 example works when run directly. E-paper retains its last image when power is removed; it only changes when a program sends a new frame.

## Publish this guide with GitHub Pages

1. Create a GitHub repository, for example `NexusOS-EInk`.
2. Upload `README.md` to the repository root. GitHub will display it automatically on the repository home page.
3. To publish the companion website too, upload `index.html` to the repository root.
4. Open **Settings → Pages**.
5. Under **Build and deployment**, choose **Deploy from a branch**.
6. Select branch `main` and folder `/(root)`, then save.
7. GitHub will show the published Pages URL in **Settings → Pages**.

## References

- [Waveshare e-Paper GitHub repository](https://github.com/waveshareteam/e-Paper)
- [Waveshare 2.13-inch e-Paper HAT wiki](https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT) — confirm the V4-specific documentation for your exact board revision.
- [Raspberry Pi SPI documentation](https://www.raspberrypi.com/documentation/computers/configuration.html#spi)

---

Nexus OS is a community-built Raspberry Pi software project. This guide documents one tested configuration; hardware revisions, operating-system releases, and Waveshare library instructions may change. Verify vendor documentation before making wiring changes.
