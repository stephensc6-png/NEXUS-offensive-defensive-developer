# Nexus OS — Raspberry Pi Zero 2 W Edition

Nexus OS is a lightweight, phone-controlled cybersecurity and engineering lab interface for Raspberry Pi Zero 2 W, built on **Raspberry Pi OS Lite (64-bit)**.

This is a starter installable system overlay, not a prebuilt flashable OS image. Install Raspberry Pi OS Lite to a microSD card first, boot the Pi, then transfer this folder and run `install.sh`.

## Features
- Responsive web UI for Android and iPhone browsers
- Defensive, Offensive, and Developer sections
- System status, network/interface information, and log view
- Safe starter utilities: ping, DNS lookup, local interface info, Python/C tool checks
- Password-protected dashboard (set during installation)
- Runs locally on the Pi; phone and Pi should be on the same network

## Install
1. Flash **Raspberry Pi OS Lite (64-bit)** for Raspberry Pi Zero 2 W with Raspberry Pi Imager.
2. Enable SSH and configure Wi-Fi in Imager, or connect locally.
3. SSH into the Pi.
4. Copy this folder to the Pi (USB, SCP, or download it from your own computer).
5. Run:
   ```bash
   cd NexusOS_PiZero2W
   chmod +x install.sh
   ./install.sh
   ```
6. Open `http://PI-IP:8080` on your Android or iPhone. The installer prints the Pi's IP and creates a login.

## Security notes
- Keep Nexus on a trusted home/lab network. Do not port-forward it to the public internet.
- Change the generated password if you reinstall or share access.
- Offensive section intentionally provides safe, authorized lab utilities only; it does not include credential theft, stealth, persistence, exploit automation, or attacks against third-party networks.
- This starter version is a web control panel over Raspberry Pi OS, not a replacement bootloader/kernel or a custom binary OS image.

## Project layout
- `app.py` — Flask web server and authenticated utility endpoints
- `templates/index.html` — mobile-friendly dashboard
- `static/style.css` — responsive theme
- `static/app.js` — frontend behavior
- `install.sh` — installs dependencies and systemd service
- `nexus.service` — service template
