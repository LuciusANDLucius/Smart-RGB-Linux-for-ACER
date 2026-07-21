<p align="center">
  <img src="./assets/logo.png" alt="Smart RGB Linux for ACER" width="120" />
</p>

<h1 align="center">Smart RGB Linux for ACER</h1>

<p align="center">
  <strong>Bring your Acer Predator / Nitro / Helios keyboard to life on Linux.</strong><br/>
  9 animated LED effects · Keyboard &amp; Mouse reactive · Desktop GUI · DKMS kernel module · One-command RPM install
</p>

<p align="center">
  <a href="https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/releases/latest"><img src="https://img.shields.io/github/v/release/LuciusANDLucius/Smart-RGB-Linux-for-ACER?style=for-the-badge&logo=github&color=FF6B00&labelColor=0D0D0D" alt="Latest Release"/></a>
  <a href="./LICENSE"><img src="https://img.shields.io/github/license/LuciusANDLucius/Smart-RGB-Linux-for-ACER?style=for-the-badge&logo=gnu&color=4CAF50&labelColor=0D0D0D" alt="License GPL-3.0"/></a>
  <a href="https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/stargazers"><img src="https://img.shields.io/github/stars/LuciusANDLucius/Smart-RGB-Linux-for-ACER?style=for-the-badge&logo=star&color=F9D423&labelColor=0D0D0D" alt="Stars"/></a>
  <a href="https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/issues"><img src="https://img.shields.io/github/issues/LuciusANDLucius/Smart-RGB-Linux-for-ACER?style=for-the-badge&logo=github&color=F44336&labelColor=0D0D0D" alt="Issues"/></a>
  <a href="https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/pulls"><img src="https://img.shields.io/badge/PRs-Welcome-FF6B00?style=for-the-badge&logo=git&labelColor=0D0D0D" alt="PRs Welcome"/></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Linux-Kernel_Module-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"/>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/DKMS-Auto_Rebuild-8B5CF6?style=flat-square&logo=gnubash&logoColor=white" alt="DKMS"/>
  <img src="https://img.shields.io/badge/Qt6-PyQt6_GUI-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6"/>
  <img src="https://img.shields.io/badge/systemd-Service-4A90D9?style=flat-square&logo=systemd&logoColor=white" alt="systemd"/>
  <img src="https://img.shields.io/badge/RPM-Fedora_|_RHEL-51A2DA?style=flat-square&logo=redhat&logoColor=white" alt="RPM"/>
</p>

---

## 🎯 The Problem

You bought an Acer gaming laptop. The RGB keyboard looks amazing — on Windows. On Linux? **Nothing works.** No effects, no brightness control, no Turbo mode. The official PredatorSense/NitroSense app doesn't exist for Linux.

**Smart RGB Linux** fixes this. It's a complete, open-source solution that gives you **animated LED effects, keyboard & mouse reactive lighting, and a graphical control panel** — all running natively on Linux through a custom kernel module.

---

## 🖼️ Demo

<p align="center">
  <img src="./assets/demo.gif" alt="Smart RGB effect demo — cycling through Rainbow, Fire, and Ocean effects" width="720" />
</p>

<p align="center">
  <em>↑ Real-time effect switching with keyboard-reactive energy</em>
</p>

|  Desktop GUI  |  Effect in Action  |
|:---:|:---:|
| ![Smart RGB GUI — Dark-themed control panel](./assets/screenshot-gui.png) | ![Keyboard glowing with Fire effect](./assets/screenshot-keyboard.png) |

---

## ✨ Features

### 🎨 9 Animated LED Effects

| # | Effect | Type | Description |
|:-:|--------|:----:|-------------|
| 0 | 🌈 **Rainbow Flow** | Ambient | Continuous rolling rainbow across all 4 zones |
| 1 | 🌌 **Galaxy Wave** | Ambient | Deep purple-blue wave with subtle star shimmer |
| 2 | 🔥 **Fire** | Ambient | Vivid orange-red flame that dances with your typing |
| 3 | 🌊 **Ocean Wave** | Ambient | Calming blue oscillation with depth variation |
| 4 | 🌅 **Aurora** | Ambient | Northern lights in green-cyan shifting hues |
| 5 | ⚡ **Lightning Storm** | Ambient | Electric bolts flash brighter as you type faster |
| 6 | 💧 **Ripple** | Interactive | Every keystroke or click sends colour ripples outward |
| 7 | 🎹 **Piano** | Interactive | Each zone lights up independently under your fingers |
| 8 | 💥 **Combo Burst** | Interactive | Hit 10 keys rapidly → full-keyboard explosion! |

### ⚡ Reactive Energy System

Your keyboard isn't just animated — **it reacts to you**.

- **Typing** adds energy → effects speed up and intensify
- **Mouse clicks** generate zone-specific flashes
- **Mouse movement** builds ambient energy over time
- **Combo system** tracks rapid keystrokes for dramatic burst effects
- Energy **decays naturally** when idle — your keyboard breathes

### 🖥️ Desktop GUI (PyQt6)

- **Dark-themed** control panel with Predator orange accent
- One-click **effect selection** for all 9 effects
- **Real-time sliders** for FPS, brightness, energy parameters
- **Service status** indicator (active / inactive)
- **Save & Apply** — writes config and restarts service instantly (graphical root prompt via polkit)
- Shows up in your **application menu** (GNOME, KDE, etc.)

### 🔧 System Integration

- **DKMS kernel module** — auto-rebuilds on kernel updates
- **systemd service** — starts on boot, restarts on failure
- **RPM packaging** — one-command install on Fedora/RHEL
- **Zero dependencies at runtime** — just Python 3 + PyQt6

---

## 📦 Installation

### Fedora / RHEL — RPM Package (Recommended)

The fastest way. Downloads the pre-built `.rpm` from [GitHub Releases](https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/releases/latest):

```bash
# Download the latest RPM
wget https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/releases/download/v1.1.0/acer-smart-rgb-1.1.0-1.fc44.noarch.rpm

# Install (handles DKMS, systemd, desktop entry — everything)
sudo dnf install ./acer-smart-rgb-1.1.0-1.fc44.noarch.rpm
```

That's it. The kernel module is compiled via DKMS, the service is enabled, and the GUI appears in your app menu.

### Ubuntu / Debian — Manual Install

```bash
# 1. Install dependencies
sudo apt install python3 python3-pyqt6 dkms make gcc policykit-1 linux-headers-$(uname -r)

# 2. Clone the repo
git clone https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER.git
cd Smart-RGB-Linux-for-ACER

# 3. Build and install the kernel module
sudo dkms add .
sudo dkms build -m facer -v 1.1.0
sudo dkms install -m facer -v 1.1.0
sudo modprobe facer

# 4. Install daemon, GUI, config, and service
sudo mkdir -p /etc/smart-rgb
sudo cp config.json /etc/smart-rgb/
sudo install -m 755 smart_rgb.py /usr/bin/smart-rgb
sudo install -m 755 smart_rgb_ui.py /usr/bin/smart-rgb-ui
sudo cp smart-rgb.service /usr/lib/systemd/system/
sudo cp smart-rgb-ui.desktop /usr/share/applications/

# 5. Enable and start
sudo systemctl daemon-reload
sudo systemctl enable --now smart-rgb.service
```

### Arch Linux — Manual Install

```bash
# 1. Install dependencies
sudo pacman -S python python-pyqt6 dkms make gcc polkit linux-headers

# 2. Clone and install (same steps 2-5 as Ubuntu above)
git clone https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER.git
cd Smart-RGB-Linux-for-ACER
sudo dkms add .
sudo dkms build -m facer -v 1.1.0
sudo dkms install -m facer -v 1.1.0
sudo modprobe facer

sudo mkdir -p /etc/smart-rgb
sudo cp config.json /etc/smart-rgb/
sudo install -m 755 smart_rgb.py /usr/bin/smart-rgb
sudo install -m 755 smart_rgb_ui.py /usr/bin/smart-rgb-ui
sudo cp smart-rgb.service /usr/lib/systemd/system/
sudo cp smart-rgb-ui.desktop /usr/share/applications/
sudo systemctl daemon-reload
sudo systemctl enable --now smart-rgb.service
```

> 💡 **Auto-rebuild on kernel updates:** DKMS automatically recompiles the kernel module whenever you update your kernel. No manual intervention needed.

---

## 🚀 Quick Start

### Launch the GUI

```bash
# From your application menu: search "Predator Smart RGB"
# Or from terminal:
smart-rgb-ui
```

### CLI / Daemon Controls

The daemon runs as a systemd service. You can also run it manually:

```bash
# Check service status
sudo systemctl status smart-rgb.service

# Restart after config changes
sudo systemctl restart smart-rgb.service

# Run daemon manually (foreground, for testing)
sudo smart-rgb
```

### Keyboard Shortcuts (while daemon is running)

| Shortcut | Action |
|----------|--------|
| <kbd>NitroSense</kbd> / <kbd>ScrollLock</kbd> / <kbd>F9</kbd> | Next effect →  |
| <kbd>Pause/Break</kbd> / <kbd>F8</kbd> | ← Previous effect |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Stop daemon |

---

## ⚙️ Configuration

All settings are stored in `/etc/smart-rgb/config.json` and can be edited via the GUI or manually:

```json
{
  "fps": 40,
  "brightness": 100,
  "effect": 0,
  "energy_gain": 0.40,
  "energy_gain_move": 0.015,
  "energy_decay": 0.03,
  "switch_key_next": [70, 67, 148, 149, 202, 203],
  "switch_key_prev": [119, 66]
}
```

<details>
<summary><strong>📖 Configuration Reference (click to expand)</strong></summary>

| Key | Type | Range | Default | Description |
|-----|:----:|:-----:|:-------:|-------------|
| `fps` | int | 10 – 120 | 40 | LED update rate. Higher = smoother but more CPU |
| `brightness` | int | 0 – 100 | 100 | Overall keyboard brightness percentage |
| `effect` | int | 0 – 8 | 0 | Active effect index (see effects table above) |
| `energy_gain` | float | 0.10 – 1.00 | 0.40 | Energy added per keystroke |
| `energy_gain_move` | float | 0.005 – 0.050 | 0.015 | Energy added per mouse move event |
| `energy_decay` | float | 0.01 – 0.15 | 0.03 | Energy decay per frame (lower = longer glow) |
| `switch_key_next` | int[] | — | `[70,67,148,149,202,203]` | Linux keycodes to cycle to next effect |
| `switch_key_prev` | int[] | — | `[119,66]` | Linux keycodes to cycle to previous effect |

</details>

---

## 💻 Supported Models

This project uses the `facer` kernel module, which supports a wide range of Acer gaming laptops:

| Series | Models | RGB | Turbo |
|--------|--------|:---:|:-----:|
| **Nitro 5** | AN515-45, AN515-55, AN515-56, AN515-57, AN515-58 | ✅ | — |
| **Nitro 5 (17")** | AN517-41 | ✅ | — |
| **Predator Helios 300** | PH315-52, PH315-53, PH315-54, PH315-55 | ✅ | ✅ |
| **Predator Helios 300 (17")** | PH317-53, PH317-54 | ✅ | ✅ |
| **Predator Helios 500** | PH517-51, PH517-52 | ✅ | ✅ |
| **Predator Helios 700** | PH717-71, PH717-72 | ✅ | ✅ |
| **Predator Helios Neo** | PHN18-71 | ✅ | ✅ |
| **Predator Triton 300** | PT314-51, PT314-52s | ✅ | Partial |
| **Predator Triton 300 SE** | PT315-51, PT315-52 | ✅ | ✅ |
| **Predator Triton 300 (16")** | PT316-51, PT316-51s | ✅ | ✅ |
| **Predator Triton 500** | PT515-51, PT515-52 | ✅ | ✅ |
| **Predator Triton 500 SE** | PT516-52s | ✅ | ✅ |
| **Predator Triton 900** | PT917-71 | ✅ | ✅ |

> **Don't see your model?** It might still work! Try installing and [open an issue](https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/issues/new) with your model number and the output of:
> ```bash
> sudo dmidecode -s system-product-name
> ```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    User Space                       │
│                                                     │
│  ┌─────────────┐    ┌──────────────────────────┐    │
│  │ smart-rgb-ui │───▶│  /etc/smart-rgb/config.json│   │
│  │  (PyQt6 GUI) │    └──────────┬───────────────┘    │
│  └─────────────┘               │                    │
│         │ pkexec               │ reads on start     │
│         ▼                      ▼                    │
│  ┌─────────────────────────────────────────┐        │
│  │           smart-rgb (daemon)            │        │
│  │  • LED engine loop (40 FPS)             │        │
│  │  • Input listener (keyboard + mouse)    │        │
│  │  • 9 animated effects + energy system   │        │
│  └───────────────┬─────────────────────────┘        │
│                  │ writes to /dev                    │
├──────────────────┼──────────────────────────────────┤
│                  │        Kernel Space               │
│                  ▼                                   │
│  ┌─────────────────────────────────────────┐        │
│  │         facer.ko (DKMS module)          │        │
│  │  • Exposes /dev/acer-gkbbl-0            │        │
│  │  • Exposes /dev/acer-gkbbl-static-0     │        │
│  │  • Talks to Acer WMI BIOS interface     │        │
│  └─────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
Smart-RGB-Linux-for-ACER/
├── src/
│   └── facer.c               # Kernel module source (Acer WMI)
├── smart_rgb.py               # RGB daemon — effects engine + input listener
├── smart_rgb_ui.py            # PyQt6 desktop GUI control panel
├── config.json                # Default configuration
├── smart-rgb.service          # systemd unit file
├── smart-rgb-ui.desktop       # Desktop entry (app menu integration)
├── acer-smart-rgb.spec        # RPM spec file (Fedora/RHEL packaging)
├── dkms.conf                  # DKMS auto-rebuild configuration
├── Makefile                   # Kernel module build system
├── facer_rgb.py               # Legacy CLI tool (single-colour static)
└── LICENSE                    # GNU GPL v3
```

---

## 🗺️ Roadmap

- [x] Custom kernel module with DKMS support
- [x] 9 animated LED effects with smooth interpolation
- [x] Keyboard & mouse reactive energy system
- [x] Combo burst mechanic (rapid keystrokes → explosion)
- [x] Desktop GUI (PyQt6) with dark theme
- [x] systemd service integration
- [x] RPM packaging for Fedora/RHEL
- [x] Configurable hotkeys for effect switching
- [x] `config.json` persistence across reboots
- [ ] Per-key RGB support (for models with per-key control)
- [ ] Turbo mode / CoolBoost toggle in GUI
- [ ] Custom fan speed curves
- [ ] Arch Linux AUR package
- [ ] DEB packaging for Ubuntu/Debian
- [ ] User-defined custom colour palettes
- [ ] Tray icon with quick effect switching

---

## 🤝 Contributing

Contributions are warmly welcomed! Whether it's a bug fix, new effect, or support for a new laptop model.

1. **Fork** the repository
2. **Create** your feature branch: `git checkout -b feature/amazing-effect`
3. **Commit** your changes: `git commit -m 'feat: add amazing new effect'`
4. **Push** to the branch: `git push origin feature/amazing-effect`
5. **Open** a Pull Request

### Ways to contribute

- 🐛 **Report bugs** — [Open an issue](https://github.com/LuciusANDLucius/Smart-RGB-Linux-for-ACER/issues/new)
- 💡 **Request features** — Describe your idea in an issue
- 🎨 **Add a new LED effect** — See `BASE_FX` array in `smart_rgb.py`
- 💻 **Test on your laptop** — Report your model + results
- 📦 **Package for your distro** — AUR, DEB, Nix, etc.
- 📝 **Improve documentation** — Fix typos, add guides

---

## 🙏 Credits

This project builds upon the incredible work of the open-source community:

| Project | Author | Description |
|---------|--------|-------------|
| [**acer-predator-turbo-and-rgb-keyboard-linux-module**](https://github.com/JafarAkhondali/acer-predator-turbo-and-rgb-keyboard-linux-module) | [JafarAkhondali](https://github.com/JafarAkhondali) | **Original kernel module** — the foundation that makes everything possible |
| [faustus](https://github.com/hackbnw/faustus) | hackbnw | Inspiration (similar project for ASUS laptops) |

### Community GUI Projects
- [Electron GUI](https://github.com/zehratullayl/Linux-Predator-GUI) by Zehra
- [wxPython GUI](https://github.com/x211321/RGB-Config-Acer-gkbbl-0) by x211321
- [PyQt GUI](https://github.com/0xb4dc0d3x/Acer-RGB-Keyboard-Linux-Module-GUI) by 0xb4dc0d3x
- [Bash CLI](https://github.com/Zeaksblog/acer-rgb-menu) by Zeaksblog

---

## ⚠️ Disclaimer

> **Use at your own risk.** Acer was not involved in developing this driver. Everything is developed by reverse engineering the official PredatorSense app. This driver interacts with low-level WMI methods that haven't been tested on all laptop series. While no bricking has been reported, proceed with caution.

---

## 📄 License

This project is licensed under the **GNU General Public License v3.0** — see the [LICENSE](./LICENSE) file for details.

---

<p align="center">
  <strong>If this project helped you, please consider giving it a ⭐ Star!</strong><br/>
  <sub>It helps others discover the project and motivates continued development.</sub>
</p>
