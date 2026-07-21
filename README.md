# 🎹 Smart RGB Linux for ACER

**Smart RGB Keyboard Daemon + Desktop GUI for Acer Predator / Nitro / Helios laptops on Linux.**

> 🔗 **Based on the original kernel module by [JafarAkhondali](https://github.com/JafarAkhondali/acer-predator-turbo-and-rgb-keyboard-linux-module)** — This fork adds an intelligent animated RGB daemon and a PyQt6 desktop control panel.

---

## ✨ What's New in This Fork

| Feature | Description |
|---------|-------------|
| 🎨 **9 Animated LED Effects** | Rainbow, Galaxy, Fire, Ocean, Aurora, Lightning, Ripple, Piano, Combo Burst |
| ⌨️ **Keyboard + Mouse Reactive** | Typing and mouse activity generate energy that modulates the LED effects |
| 🖥️ **Desktop GUI (PyQt6)** | Dark-themed control panel — select effects, adjust parameters, apply instantly |
| 📦 **RPM Package** | One-command install on Fedora/RHEL with DKMS, systemd service, and desktop entry |
| ⚡ **CPU/RAM Optimised** | Only sends data to kernel when colours actually change |

---

## 🖼️ LED Effects

| # | Effect | Description |
|---|--------|-------------|
| 0 | 🌈 Rainbow Flow | Continuous rolling rainbow stream |
| 1 | 🌌 Galaxy Wave | Gentle shifting purple/blue wave |
| 2 | 🔥 Fire | Vivid orange-red flame effect |
| 3 | 🌊 Ocean Wave | Rhythmic blue oscillation |
| 4 | 🌅 Aurora | Green aurora with shifting hues |
| 5 | ⚡ Lightning Storm | Electric blue bolts flashing |
| 6 | 💧 Ripple | Keystrokes & mouse create colour ripples *(interactive)* |
| 7 | 🎹 Piano | Zone lights up under your hand / mouse *(interactive)* |
| 8 | 💥 Combo Burst | Hit 10 keys/clicks rapidly → explosion! *(interactive)* |

---

## 📦 Installation

### Option 1: RPM Package (Fedora / RHEL)

```bash
# Install the RPM (includes kernel module, daemon, GUI, and systemd service)
sudo dnf install ./acer-smart-rgb-1.1.0-1.fc44.noarch.rpm

# The service starts automatically on boot
sudo systemctl start smart-rgb.service
```

### Option 2: Manual Install

```bash
# 1. Build and install the kernel module (DKMS)
sudo dkms add .
sudo dkms install -m facer -v 0.2

# 2. Load the module
sudo modprobe facer

# 3. Copy config and service
sudo mkdir -p /etc/smart-rgb
sudo cp config.json /etc/smart-rgb/
sudo cp smart-rgb.service /usr/lib/systemd/system/
sudo cp smart_rgb.py /usr/bin/smart-rgb
sudo cp smart_rgb_ui.py /usr/bin/smart-rgb-ui
sudo chmod +x /usr/bin/smart-rgb /usr/bin/smart-rgb-ui

# 4. Enable and start
sudo systemctl daemon-reload
sudo systemctl enable --now smart-rgb.service
```

### Dependencies

```bash
# Fedora / RHEL
sudo dnf install python3 python3-pyqt6 dkms make gcc polkit

# Ubuntu / Debian
sudo apt install python3 python3-pyqt6 dkms make gcc policykit-1
```

---

## 🖥️ Desktop GUI

Launch the control panel from your application menu (**Predator Smart RGB**) or from terminal:

```bash
smart-rgb-ui
```

The GUI allows you to:
- **Select any of the 9 LED effects** with one click
- **Adjust parameters**: FPS, brightness, energy gain, mouse gain, decay
- **Configure hotkeys**: customise Next/Prev effect keycodes
- **View service status**: see if the daemon is running
- **Save & Apply**: writes to `/etc/smart-rgb/config.json` and restarts the service (prompts for root password via graphical dialog)

---

## ⚙️ Configuration

Configuration is stored in `/etc/smart-rgb/config.json`:

```json
{
  "fps": 40,
  "brightness": 100,
  "effect": 0,
  "switch_key_next": [70, 67, 148, 149, 202, 203],
  "switch_key_prev": [119, 66],
  "energy_gain": 0.40,
  "energy_gain_move": 0.015,
  "energy_decay": 0.03
}
```

| Key | Type | Description |
|-----|------|-------------|
| `fps` | int | LED update rate (10–120) |
| `brightness` | int | Brightness percentage (0–100) |
| `effect` | int | Active effect index (0–8) |
| `switch_key_next` | int[] | Linux keycodes for "next effect" |
| `switch_key_prev` | int[] | Linux keycodes for "previous effect" |
| `energy_gain` | float | Energy added per keystroke (0.1–1.0) |
| `energy_gain_move` | float | Energy added per mouse movement (0.005–0.05) |
| `energy_decay` | float | Energy decay rate per frame (0.01–0.15) |

---

## 🎮 Keyboard Controls (Runtime)

| Key | Action |
|-----|--------|
| NitroSense / PredatorSense / ScrollLock / F9 | Next effect |
| Pause/Break / F8 | Previous effect |
| Ctrl+C | Quit daemon |

---

## 🔧 Supported Devices

See the full compatibility table at the **[original project](https://github.com/JafarAkhondali/acer-predator-turbo-and-rgb-keyboard-linux-module#will-this-work-on-my-laptop)**.

Generally supported: **AN515, AN517, PH315, PH317, PH517, PHN18, PT314, PT315, PT316, PT515, PT516, PT917** and more.

---

## 📁 Project Structure

```
├── smart_rgb.py          # RGB daemon (runs as systemd service)
├── smart_rgb_ui.py       # PyQt6 desktop GUI
├── smart-rgb.service     # systemd unit file
├── smart-rgb-ui.desktop  # .desktop entry (app menu)
├── config.json           # default configuration
├── acer-smart-rgb.spec   # RPM spec file
├── dkms.conf             # DKMS configuration
├── src/facer.c           # kernel module source
├── Makefile              # kernel module build
└── facer_rgb.py          # legacy CLI RGB control
```

---

## 🙏 Credits & Original Project

This project is a fork and extension of:

**[acer-predator-turbo-and-rgb-keyboard-linux-module](https://github.com/JafarAkhondali/acer-predator-turbo-and-rgb-keyboard-linux-module)** by [JafarAkhondali](https://github.com/JafarAkhondali)

The original project provides the Linux kernel module (`facer`) that enables communication with the Acer WMI interface for RGB keyboard control and Turbo mode. Inspired by [faustus (for ASUS)](https://github.com/hackbnw/faustus).

> **⚠️ Warning:** Use at your own risk! Acer was not involved in developing this driver. Everything is developed by reverse engineering the official Predator Sense app. This driver interacts with low-level WMI methods that haven't been tested on all series.

### Other Community GUIs
- [Electron GUI](https://github.com/zehratullayl/Linux-Predator-GUI) by Zehra
- [wxPython GUI](https://github.com/x211321/RGB-Config-Acer-gkbbl-0) by x211321
- [PyQt GUI](https://github.com/0xb4dc0d3x/Acer-RGB-Keyboard-Linux-Module-GUI) by 0xb4dc0d3x
- [Bash CLI](https://github.com/Zeaksblog/acer-rgb-menu) by Zeaksblog

---

## 📄 License

GNU General Public License v3
