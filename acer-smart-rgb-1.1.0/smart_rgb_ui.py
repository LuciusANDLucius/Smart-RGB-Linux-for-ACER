#!/usr/bin/env python3
"""
smart_rgb_ui.py — Desktop GUI for Acer Predator Smart RGB Control
Allows selecting LED effects, adjusting parameters, and saving to
/etc/smart-rgb/config.json then restarting smart-rgb.service.
"""
import sys
import json
import os
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QSlider, QPushButton, QLineEdit, QMessageBox, QGroupBox,
    QFormLayout, QButtonGroup, QScrollArea, QFrame,
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal

# ─────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────
CONFIG_PATH  = "/etc/smart-rgb/config.json"
SERVICE_NAME = "smart-rgb.service"

EFFECT_NAMES = [
    ("🌈", "Rainbow Flow",     "Continuous rolling rainbow stream"),
    ("🌌", "Galaxy Wave",      "Gentle shifting purple/blue wave"),
    ("🔥", "Fire",             "Vivid orange-red flame effect"),
    ("🌊", "Ocean Wave",       "Rhythmic blue oscillation"),
    ("🌅", "Aurora",           "Green aurora with shifting hues"),
    ("⚡", "Lightning Storm",  "Electric blue bolts flashing"),
    ("💧", "Ripple",           "Keystrokes & mouse clicks spread colour ripples"),
    ("🎹", "Piano",            "Each zone lights up under your hand / mouse"),
    ("💥", "Combo Burst",      "Hit 10 keys/clicks rapidly → explosion!"),
]

# ─────────────────────────────────────────────
# Stylesheet
# ─────────────────────────────────────────────
QSS = """
* { font-family: 'Inter', 'Roboto', 'Segoe UI', sans-serif; }

QMainWindow, QWidget#root { background-color: #0D0D0D; }

QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }

QGroupBox {
    border: 1px solid #2A2A2A;
    border-radius: 10px;
    margin-top: 18px;
    background-color: #161616;
    padding: 8px 6px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 2px 8px;
    color: #FF6B00;
    font-weight: bold;
    font-size: 12px;
    letter-spacing: 1px;
}

QLabel               { background: transparent; color: #C8C8C8; font-size: 13px; }
QLabel#title         { font-size: 22px; font-weight: bold; color: #FFF; letter-spacing: 3px; }
QLabel#subtitle      { font-size: 12px; color: #666; letter-spacing: 1px; }

QSlider::groove:horizontal  { height: 5px; background: #2A2A2A; border-radius: 3px; }
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #FF6B00, stop:1 #FF9500);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #FF6B00; width:14px; height:14px;
    margin: -5px 0; border-radius:7px; border:2px solid #0D0D0D;
}
QSlider::handle:horizontal:hover { background: #FF8C00; }

QLineEdit {
    background-color: #1E1E1E; border: 1px solid #333;
    border-radius: 6px; padding: 6px 10px; color: #FFF; font-size: 13px;
}
QLineEdit:focus { border-color: #FF6B00; }

QPushButton#btn_apply {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #E65C00, stop:1 #F9D423);
    color: #0D0D0D; border: none; border-radius: 8px;
    padding: 12px 0; font-weight: bold; font-size: 14px; letter-spacing: 1px;
}
QPushButton#btn_apply:hover  { background: #FF7A00; color: #FFF; }
QPushButton#btn_apply:pressed { background: #CC5500; }

QPushButton#btn_refresh {
    background: transparent; color: #666;
    border: 1px solid #2A2A2A; border-radius: 6px;
    padding: 6px 14px; font-size: 12px;
}
QPushButton#btn_refresh:hover { border-color: #555; color: #AAA; }

QFrame#divider { background-color: #2A2A2A; max-height: 1px; }
"""

EFFECT_BTN_QSS = """
    QPushButton {
        background:#1E1E1E; color:#AAAAAA; border:1px solid #2D2D2D;
        border-radius:8px; padding:9px 10px; font-size:12px; text-align:left;
    }
    QPushButton:hover  { background:#252525; border-color:#FF6B00; color:#FFF; }
    QPushButton:checked {
        background:#1A0A00; border:2px solid #FF6B00;
        color:#FF6B00; font-weight:bold;
    }
"""


# ─────────────────────────────────────────────
# Background thread: check service status
# ─────────────────────────────────────────────
class ServiceStatusThread(QThread):
    status_ready = pyqtSignal(str)

    def run(self):
        try:
            r = subprocess.run(
                ["systemctl", "is-active", SERVICE_NAME],
                capture_output=True, text=True, timeout=3
            )
            self.status_ready.emit(r.stdout.strip())
        except Exception:
            self.status_ready.emit("unknown")


# ─────────────────────────────────────────────
# Main window
# ─────────────────────────────────────────────
class SmartRGBApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Predator Smart RGB — Control Panel")
        self.setMinimumSize(600, 780)
        self.setStyleSheet(QSS)

        self.current_effect = 0
        self.config_data = {
            "fps": 40, "brightness": 100,
            "switch_key_next": [70, 67, 148, 149, 202, 203],
            "switch_key_prev": [119, 66],
            "energy_gain": 0.40, "energy_gain_move": 0.015,
            "energy_decay": 0.03, "effect": 0,
        }

        self._build_ui()
        self.load_config()
        self.refresh_status()

    # ──────────────────── Build UI ────────────────────
    def _build_ui(self):
        root = QWidget(); root.setObjectName("root")
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        content = QWidget(); content.setObjectName("root")
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        lbl_title = QLabel("PREDATOR SMART RGB")
        lbl_title.setObjectName("title")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_sub = QLabel("Keyboard LED Control Panel")
        lbl_sub.setObjectName("subtitle")
        lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_sub)

        # Service status row
        status_row = QHBoxLayout()
        lbl_svc = QLabel("Service:")
        lbl_svc.setFixedWidth(55)
        self.lbl_status = QLabel("Checking…")
        self.lbl_status.setStyleSheet("color:#888; font-size:12px;")
        btn_refresh = QPushButton("↻ Refresh")
        btn_refresh.setObjectName("btn_refresh")
        btn_refresh.setFixedWidth(90)
        btn_refresh.clicked.connect(self.refresh_status)
        status_row.addWidget(lbl_svc)
        status_row.addWidget(self.lbl_status)
        status_row.addStretch()
        status_row.addWidget(btn_refresh)
        layout.addLayout(status_row)

        div = QFrame(); div.setObjectName("divider"); div.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(div)

        # Effect selector
        eff_group = QGroupBox("LED Effect")
        eff_lay = QVBoxLayout(eff_group)
        eff_lay.setSpacing(6)

        self.effect_btns = []
        self.effect_btn_group = QButtonGroup(self)
        self.effect_btn_group.setExclusive(True)

        for i, (emoji, name, desc) in enumerate(EFFECT_NAMES):
            btn = QPushButton(f"  {emoji}  [{i}]  {name}  —  {desc}")
            btn.setCheckable(True)
            btn.setStyleSheet(EFFECT_BTN_QSS)
            btn.clicked.connect(lambda checked, idx=i: self._select_effect(idx))
            self.effect_btn_group.addButton(btn, i)
            self.effect_btns.append(btn)
            eff_lay.addWidget(btn)
        layout.addWidget(eff_group)

        # Basic settings
        basic_group = QGroupBox("Basic Settings")
        basic_lay = QVBoxLayout(basic_group)
        self.sl_fps,        _ = self._slider_row("Speed (FPS)",        basic_lay, 10, 120,  40,    1, "FPS")
        self.sl_brightness, _ = self._slider_row("Brightness",         basic_lay,  0, 100, 100,    1, "%")
        layout.addWidget(basic_group)

        # Energy settings
        eng_group = QGroupBox("Interactive Response (Energy)")
        eng_lay = QVBoxLayout(eng_group)
        self.sl_gain,  _ = self._slider_row("Keystroke energy (gain)",  eng_lay, 10, 100, 40,  100, "×0.01")
        self.sl_move,  _ = self._slider_row("Mouse move energy",        eng_lay,  5,  50, 15, 1000, "×0.001")
        self.sl_decay, _ = self._slider_row("Colour decay",             eng_lay,  1,  15,  3,  100, "×0.01")
        layout.addWidget(eng_group)

        # Key bindings
        keys_group = QGroupBox("Effect Switch Keys  (Linux keycodes, comma-separated)")
        keys_lay = QFormLayout(keys_group)
        keys_lay.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self.inp_next = QLineEdit(); self.inp_next.setPlaceholderText("70, 67, 148, 149…")
        self.inp_prev = QLineEdit(); self.inp_prev.setPlaceholderText("119, 66…")
        keys_lay.addRow("Next effect:", self.inp_next)
        keys_lay.addRow("Prev effect:", self.inp_prev)
        layout.addWidget(keys_group)

        # Apply button
        self.btn_apply = QPushButton("⚡  SAVE & APPLY")
        self.btn_apply.setObjectName("btn_apply")
        self.btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_apply.clicked.connect(self.save_and_apply)
        layout.addWidget(self.btn_apply)
        layout.addSpacing(8)

    def _slider_row(self, label, parent_layout, mn, mx, default, divisor, unit):
        row = QHBoxLayout()
        lbl = QLabel(label); lbl.setFixedWidth(200)
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(mn, mx); sl.setValue(default)
        val_str = f"{default/divisor:.3f}" if divisor > 1 else str(default)
        val_lbl = QLabel(f"{val_str} {unit}")
        val_lbl.setFixedWidth(85)
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        sl.valueChanged.connect(
            lambda v, l=val_lbl, d=divisor, u=unit:
                l.setText(f"{v/d:.3f} {u}" if d > 1 else f"{v} {u}")
        )
        row.addWidget(lbl); row.addWidget(sl); row.addWidget(val_lbl)
        parent_layout.addLayout(row)
        return sl, val_lbl

    def _select_effect(self, idx):
        self.current_effect = idx
        for i, btn in enumerate(self.effect_btns):
            btn.setChecked(i == idx)

    # ──────────────────── Logic ────────────────────
    def refresh_status(self):
        self.lbl_status.setText("Checking…")
        self.lbl_status.setStyleSheet("color:#888; font-size:12px;")
        self._svc_thread = ServiceStatusThread()
        self._svc_thread.status_ready.connect(self._on_status)
        self._svc_thread.start()

    def _on_status(self, state):
        if state == "active":
            self.lbl_status.setText("● Running (active)")
            self.lbl_status.setStyleSheet("color:#4CAF50; font-size:12px; font-weight:bold;")
        elif state == "inactive":
            self.lbl_status.setText("○ Stopped (inactive)")
            self.lbl_status.setStyleSheet("color:#F44336; font-size:12px; font-weight:bold;")
        else:
            self.lbl_status.setText("? Unknown")
            self.lbl_status.setStyleSheet("color:#888; font-size:12px;")

    def load_config(self):
        path = CONFIG_PATH
        if not os.path.exists(path):
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        if not os.path.exists(path):
            return
        try:
            with open(path, "r") as f:
                cfg = json.load(f)
            self.config_data.update(cfg)
            self.sl_fps.setValue(cfg.get("fps", 40))
            self.sl_brightness.setValue(cfg.get("brightness", 100))
            self.sl_gain.setValue(int(cfg.get("energy_gain", 0.40) * 100))
            self.sl_move.setValue(int(cfg.get("energy_gain_move", 0.015) * 1000))
            self.sl_decay.setValue(int(cfg.get("energy_decay", 0.03) * 100))
            self.inp_next.setText(", ".join(map(str, cfg.get("switch_key_next", []))))
            self.inp_prev.setText(", ".join(map(str, cfg.get("switch_key_prev", []))))
            self._select_effect(max(0, min(8, int(cfg.get("effect", 0)))))
        except Exception as e:
            QMessageBox.warning(self, "Config Error", str(e))

    def save_and_apply(self):
        def parse_keys(text):
            return [int(x.strip()) for x in text.split(",") if x.strip().isdigit()]

        self.config_data.update({
            "fps":              self.sl_fps.value(),
            "brightness":       self.sl_brightness.value(),
            "energy_gain":      round(self.sl_gain.value()  / 100.0,  3),
            "energy_gain_move": round(self.sl_move.value()  / 1000.0, 4),
            "energy_decay":     round(self.sl_decay.value() / 100.0,  3),
            "switch_key_next":  parse_keys(self.inp_next.text()),
            "switch_key_prev":  parse_keys(self.inp_prev.text()),
            "effect":           self.current_effect,
        })

        tmp = "/tmp/smart_rgb_cfg_tmp.json"
        try:
            with open(tmp, "w") as f:
                json.dump(self.config_data, f, indent=2)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Cannot write temp file: {e}")
            return

        root_cmd = f"cp {tmp} {CONFIG_PATH} && systemctl restart {SERVICE_NAME}"

        if os.access(CONFIG_PATH, os.W_OK) or os.access(os.path.dirname(CONFIG_PATH), os.W_OK):
            result = subprocess.run(root_cmd, shell=True, capture_output=True, text=True)
            ok = result.returncode == 0
        else:
            # Use pkexec to show a graphical authentication dialog
            result = subprocess.run(
                ["pkexec", "sh", "-c", root_cmd],
                capture_output=True, text=True
            )
            ok = result.returncode == 0

        if ok:
            QMessageBox.information(
                self, "Applied ✓",
                f"Configuration saved and service restarted!\n\n"
                f"Active effect: [{self.current_effect}] "
                f"{EFFECT_NAMES[self.current_effect][1]}"
            )
            QTimer.singleShot(800, self.refresh_status)
        else:
            err = result.stderr or result.stdout or "(no error message)"
            QMessageBox.warning(
                self, "Apply Failed",
                f"Could not save config or restart service.\n\n"
                f"Details:\n{err}\n\n"
                f"Try running the app as root:\n"
                f"  sudo smart-rgb-ui"
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Predator Smart RGB")
    win = SmartRGBApp()
    win.show()
    sys.exit(app.exec())
