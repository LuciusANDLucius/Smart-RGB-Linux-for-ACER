#!/usr/bin/env python3
"""
smart_rgb.py — Smart RGB keyboard daemon for Acer Predator (CPU/RAM optimised + Mouse support)
=======================================================================
Features:
  • Low CPU/RAM usage: only sends signal when colours actually change.
  • Mouse support: movement, clicks, and spraying all generate light energy.
  • NitroSense / PredatorSense key integration: hard key or ScrollLock/F9 to cycle effects.

Controls:
  NitroSense / Predator / ScrollLock / F9   → Next effect
  Pause/Break / F8                          → Previous effect
  Ctrl+C                                    → Quit
"""

import os, sys, time, struct, select, threading, math, colorsys, glob, json

# ══════════════════════════════════════════════════════════════
# Defaults  (overridden by /etc/smart-rgb/config.json)
# ══════════════════════════════════════════════════════════════
ZONES      = [1, 2, 3, 4]
FPS        = 40
BRIGHTNESS = 100

SMOOTH     = 0.40
SMOOTH_EVT = 0.60

ENERGY_GAIN      = 0.40
ENERGY_GAIN_MOVE = 0.015
ENERGY_DECAY     = 0.03

COMBO_THRESHOLD = 10
COMBO_WINDOW    = 0.25

# Effect switch keys
SWITCH_KEY_NEXT = {70, 67, 148, 149, 202, 203}
SWITCH_KEY_PREV = {119, 66}

# ──────────────────────────────────────────────────────────────
# Load configuration
# _cfg_effect is a staging variable; assigned to current_effect
# AFTER the global state block so it isn't overwritten by the
# "current_effect = 0" initialiser below.
# ──────────────────────────────────────────────────────────────
_cfg_effect = 0
config_path = "/etc/smart-rgb/config.json"
if os.path.exists(config_path):
    try:
        with open(config_path, "r") as f:
            cfg = json.load(f)
            if "fps"             in cfg: FPS              = cfg["fps"]
            if "brightness"      in cfg: BRIGHTNESS        = cfg["brightness"]
            if "energy_gain"     in cfg: ENERGY_GAIN       = cfg["energy_gain"]
            if "energy_gain_move"in cfg: ENERGY_GAIN_MOVE  = cfg["energy_gain_move"]
            if "energy_decay"    in cfg: ENERGY_DECAY      = cfg["energy_decay"]
            if "switch_key_next" in cfg: SWITCH_KEY_NEXT   = set(cfg["switch_key_next"])
            if "switch_key_prev" in cfg: SWITCH_KEY_PREV   = set(cfg["switch_key_prev"])
            if "effect"          in cfg: _cfg_effect        = max(0, min(8, int(cfg["effect"])))
    except Exception as e:
        print(f"Config load error: {e}")

DT = 1.0 / FPS

# Kernel devices
DEV_STATIC = "/dev/acer-gkbbl-static-0"
DEV_MAIN   = "/dev/acer-gkbbl-0"

INPUT_FMT  = "llHHi"
INPUT_SIZE = struct.calcsize(INPUT_FMT)
EV_KEY  = 0x01
EV_REL  = 0x02          # Mouse move events
BTN_MOUSE = {272, 273, 274}   # Left, right, middle click

# ══════════════════════════════════════════════════════════════
# Global state
# ══════════════════════════════════════════════════════════════
running        = True
typing_energy  = 0.0
current_effect = _cfg_effect   # Loaded from config (not reset to 0)

ev_lock       = threading.Lock()
ripples       = []
flashes       = []
bursts        = []

ripple_hue    = 0.0
combo_count   = 0
last_key_time = 0.0

EFFECT_NAMES = [
    "🌈  Rainbow Flow",
    "🌌  Galaxy Wave",
    "🔥  Fire",
    "🌊  Ocean Wave",
    "🌅  Aurora",
    "⚡  Lightning Storm",
    "💧  Ripple   — Keystrokes/mouse create colour ripples!",
    "🎹  Piano    — Zone lights up under your hand / mouse!",
    "💥  Combo    — Hit 10 keys/clicks quickly → burst!",
]
INTERACTIVE = {6, 7, 8}

# Piano zone: fixed base hue per zone
ZONE_HUE = [0.0, 0.33, 0.55, 0.75]

# Linux keycode → zone index 0-3
KEY_ZONE = {
    1:0,59:0,60:0,61:0,62:0, 41:0,2:0,3:0,4:0,5:0,
    15:0,16:0,17:0,18:0,19:0, 58:0,30:0,31:0,32:0,33:0,
    42:0,44:0,45:0,46:0,47:0, 29:0,125:0,56:0,
    63:1,64:1, 6:1,7:1, 20:1,21:1, 34:1,35:1, 48:1,49:1, 57:1,
    65:2,66:2, 8:2,9:2, 22:2,23:2, 36:2,37:2, 50:2,51:2,
    67:3,68:3,87:3,88:3, 10:3,11:3,12:3,13:3,14:3,
    24:3,25:3,26:3,27:3,43:3, 38:3,39:3,40:3,28:3,
    52:3,53:3,54:3, 97:3,100:3,
    103:3,105:3,106:3,108:3, 111:3,110:3,102:3,107:3,
}

# ══════════════════════════════════════════════════════════════
# Hardware: write directly to kernel device
# ══════════════════════════════════════════════════════════════
_fd_static = None
_fd_main   = None
_use_fallback = False
_last_written_colors = []

def hw_init():
    global _fd_static, _fd_main, _use_fallback, _last_written_colors
    _last_written_colors = [(0,0,0)] * 4
    try:
        _fd_static = open(DEV_STATIC, "wb", buffering=0)
        _fd_main   = open(DEV_MAIN,   "wb", buffering=0)
        p = bytearray(16)
        p[2] = BRIGHTNESS
        p[9] = 1
        _fd_main.write(bytes(p))
        print(f"  ✔ Writing directly to {DEV_STATIC}")
        return True
    except Exception as e:
        print(f"  ⚠ Cannot open device ({e}) → falling back to os.system")
        _use_fallback = True
        return False

def hw_close():
    for fd in (_fd_static, _fd_main):
        if fd:
            try: fd.close()
            except: pass

_COMMIT = bytearray(16)
_COMMIT[2] = BRIGHTNESS
_COMMIT[9] = 1

def hw_write(colors):
    global _last_written_colors
    # CPU optimisation: only send to kernel when colours actually changed
    if colors == _last_written_colors:
        return
    _last_written_colors = colors.copy()

    if _use_fallback:
        for i, (r, g, b) in enumerate(colors):
            zone = i + 1
            os.system(f"./facer_rgb.py -m 0 -z {zone} -cR {r} -cG {g} -cB {b} >/dev/null 2>&1")
        return
    try:
        for i, (r, g, b) in enumerate(colors):
            p = bytearray(4)
            p[0] = 1 << i
            p[1] = r; p[2] = g; p[3] = b
            _fd_static.write(bytes(p))
        _fd_main.write(_COMMIT)
    except Exception:
        pass

def hw_off():
    hw_write([(0,0,0)] * 4)

# ══════════════════════════════════════════════════════════════
# Colour utilities
# ══════════════════════════════════════════════════════════════
def hsv255(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0., min(1., s)), max(0., min(1., v)))
    return int(r * 255), int(g * 255), int(b * 255)

def lerp(a, b, t):
    return a + (b - a) * t

# ══════════════════════════════════════════════════════════════
# Interactive event classes
# ══════════════════════════════════════════════════════════════
class Ripple:
    LIFE = 1.1
    def __init__(self, origin, hue):
        self.origin = origin
        self.hue    = hue
        self.t0     = time.time()
    def alive(self, now): return (now - self.t0) < self.LIFE
    def sample(self, zi, now):
        age = now - self.t0
        if age >= self.LIFE: return 0,0,0,0.0
        p = age / self.LIFE
        front = p * 4.2
        dist = abs(zi - self.origin)
        if dist > front: return 0,0,0,0.0
        arrival = dist / 4.2
        local_t = (p - arrival) / max(1e-6, 1.0 - arrival)
        alpha = max(0.0, math.sin(local_t * math.pi) ** 0.7 * (1.0 - p * 0.45))
        r,g,b = hsv255(self.hue, 1.0, 1.0)
        return r, g, b, alpha

class ZoneFlash:
    LIFE = 0.55
    def __init__(self, zi, hue):
        self.zi = zi; self.hue = hue; self.t0 = time.time()
    def alive(self, now): return (now - self.t0) < self.LIFE
    def sample(self, zi, now):
        if zi != self.zi: return 0,0,0,0.0
        age = now - self.t0
        if age >= self.LIFE: return 0,0,0,0.0
        alpha = math.sin((age / self.LIFE) * math.pi) ** 0.5
        r,g,b = hsv255(self.hue, 0.75, 1.0)
        return r, g, b, alpha

class Burst:
    LIFE = 1.0
    def __init__(self, intensity):
        self.intensity = min(1.8, intensity)
        self.t0 = time.time()
    def alive(self, now): return (now - self.t0) < self.LIFE
    def sample(self, zi, now):
        age = now - self.t0
        if age >= self.LIFE: return 0,0,0,0.0
        delay = zi * 0.05
        age_loc = age - delay
        if age_loc <= 0: return 0,0,0,0.0
        t = min(1.0, max(0.0, age_loc / (self.LIFE - delay) if self.LIFE > delay else 1.0))
        alpha = math.sin(t * math.pi) ** 0.6 * self.intensity
        sat = t * 0.55
        r,g,b = hsv255(0.10, sat, 1.0)
        return r, g, b, min(2.0, alpha)

# ══════════════════════════════════════════════════════════════
# Background effect functions (Fast math)
# ══════════════════════════════════════════════════════════════
def fx_rainbow(t, zi, e):
    return hsv255((t * 0.35 + zi * 0.6) % 1.0, 1.0, 0.50 + e * 0.50)

def fx_galaxy(t, zi, e):
    p = t * 0.65 + zi * 0.95
    val = min(1.0, 0.40 + (math.sin(p * 0.8) + 1) / 2 * 0.42 + e * 0.15)
    val = min(1.0, val * (1.0 + math.sin(t * 13 + zi * 8.7) * 0.04 * e))
    return hsv255(0.72 + math.sin(p) * (0.09 + e * 0.07), 0.90 + math.sin(p * 1.4) * 0.08, val)

def fx_fire(t, zi, e):
    p = t * 1.5 + zi * 0.65
    f = (math.sin(p * 2.3) + math.sin(p * 3.9) * 0.6) / 1.6
    return hsv255(0.035 + f * 0.05 + e * 0.04, 1.0, min(1.0, max(0.28, 0.58 + f * 0.28 + e * 0.14)))

def fx_ocean(t, zi, e):
    p = t * 0.85 + zi * 0.9
    c = (math.sin(p) + math.sin(p * 1.7 + 1.3) * 0.55) / 1.55
    return hsv255(0.505 + c * 0.055 + e * 0.035, 0.82 + c * 0.12, min(1.0, max(0.22, 0.38 + (c + 1) / 2 * 0.38 + e * 0.22)))

def fx_aurora(t, zi, e):
    p = t * 0.45 + zi * 1.15
    pulse = (math.sin(t * 2.2 + zi * 0.45) + 1) / 2
    return hsv255(0.30 + (math.sin(p) + 1) / 2 * 0.50, 0.68 + math.sin(p * 0.75) * 0.28, min(1.0, 0.32 + pulse * 0.38 + e * 0.28))

def fx_lightning(t, zi, e):
    bolt = max(0.0, math.sin(t * 25 + zi * 18) * math.sin(t * 12 + zi * 6))
    bi = bolt * e * 1.3
    hue = 0.55 if bi >= 0.48 else 0.60 + math.sin(t * 0.38 + zi * 0.65) * 0.055
    return hsv255(hue, max(0.0, 1.0 - bi * 0.85), min(1.0, 0.28 + e * 0.32 + bi * 0.72))

def fx_ripple_bg(t, zi, e):  return hsv255((t * 0.20 + zi * 0.50) % 1.0, 0.95, 0.08 + e * 0.06)
def fx_piano_bg(t, zi, e):   return hsv255(ZONE_HUE[zi], 0.95, 0.03 + ((math.sin(t * 1.8 + zi * 0.95) + 1) / 2) * 0.06)
def fx_combo_bg(t, zi, e):   return hsv255((t * 0.10 + zi * 0.20) % 1.0, 1.0, max(0.05, 0.06 + min(1.0, combo_count / COMBO_THRESHOLD) * 0.38 + math.sin(t * 2.2 + zi * 0.55) * 0.04))

BASE_FX = [fx_rainbow, fx_galaxy, fx_fire, fx_ocean, fx_aurora, fx_lightning, fx_ripple_bg, fx_piano_bg, fx_combo_bg]

# ══════════════════════════════════════════════════════════════
# LED Engine
# ══════════════════════════════════════════════════════════════
def led_engine():
    global typing_energy, running, current_effect
    cur = [[0.0, 0.0, 0.0] for _ in range(4)]
    step = 0.0

    while running:
        t0_frame = time.perf_counter()

        typing_energy = max(0.0, typing_energy - ENERGY_DECAY)
        e = typing_energy
        eff = current_effect
        fn = BASE_FX[eff]
        now = time.time()

        targets = [[float(c) for c in fn(step, i, e)] for i in range(4)]

        is_interactive = eff in INTERACTIVE
        if is_interactive:
            with ev_lock:
                snap_r = ripples[:]
                snap_f = flashes[:]
                snap_b = bursts[:]
            for i in range(4):
                for evt_list in (snap_r, snap_f, snap_b):
                    for evt in evt_list:
                        er, eg, eb, alpha = evt.sample(i, now)
                        if alpha > 0:
                            targets[i][0] = min(255.0, targets[i][0] + er * alpha)
                            targets[i][1] = min(255.0, targets[i][1] + eg * alpha)
                            targets[i][2] = min(255.0, targets[i][2] + eb * alpha)

        sm = SMOOTH_EVT if is_interactive else SMOOTH
        output = []
        for i in range(4):
            for c in range(3):
                cur[i][c] = lerp(cur[i][c], targets[i][c], sm)
            output.append((
                max(0, min(255, int(cur[i][0] + 0.5))),
                max(0, min(255, int(cur[i][1] + 0.5))),
                max(0, min(255, int(cur[i][2] + 0.5)))
            ))

        hw_write(output)

        if is_interactive:
            with ev_lock:
                ripples[:] = [r for r in ripples if r.alive(now)]
                flashes[:] = [f for f in flashes if f.alive(now)]
                bursts[:]  = [b for b in bursts  if b.alive(now)]

        step += 0.06 + e * 0.20
        elapsed = time.perf_counter() - t0_frame
        sleep_t = DT - elapsed
        if sleep_t > 0:
            time.sleep(sleep_t)

# ══════════════════════════════════════════════════════════════
# Input handling (Keyboard + Mouse)
# ══════════════════════════════════════════════════════════════
def switch_effect(direction):
    global current_effect, combo_count
    current_effect = (current_effect + direction) % len(EFFECT_NAMES)
    with ev_lock:
        ripples.clear(); flashes.clear(); bursts.clear()
    combo_count = 0
    arrow = "→" if direction > 0 else "←"
    sys.stdout.write(f"\r{arrow} [{current_effect}] {EFFECT_NAMES[current_effect]}              \n")
    sys.stdout.flush()

def trigger_interactive(zi, now, eff):
    global ripple_hue, combo_count, last_key_time
    if eff == 6:
        ripple_hue = (ripple_hue + 0.13) % 1.0
        with ev_lock:
            if len(ripples) < 12: ripples.append(Ripple(zi, ripple_hue))
    elif eff == 7:
        hue = (ZONE_HUE[zi] + ripple_hue * 0.4) % 1.0
        ripple_hue = (ripple_hue + 0.09) % 1.0
        with ev_lock:
            if len(flashes) < 16: flashes.append(ZoneFlash(zi, hue))
    elif eff == 8:
        if now - last_key_time <= COMBO_WINDOW: combo_count += 1
        else: combo_count = 1
        last_key_time = now
        prog_hue = (combo_count / COMBO_THRESHOLD) * 0.30
        with ev_lock:
            if len(flashes) < 16: flashes.append(ZoneFlash(zi, prog_hue))
        if combo_count >= COMBO_THRESHOLD:
            intensity = 1.0 + (combo_count - COMBO_THRESHOLD) * 0.12
            with ev_lock: bursts.append(Burst(intensity))
            combo_count = 0
            sys.stdout.write("\r💥 COMBO BURST!              \n")
            sys.stdout.flush()

def on_key(code):
    global typing_energy
    if code in SWITCH_KEY_NEXT: switch_effect(+1); return
    if code in SWITCH_KEY_PREV: switch_effect(-1); return

    typing_energy = min(1.0, typing_energy + ENERGY_GAIN)
    trigger_interactive(KEY_ZONE.get(code, 1), time.time(), current_effect)

def on_mouse_click():
    global typing_energy
    typing_energy = min(1.0, typing_energy + ENERGY_GAIN)
    trigger_interactive(3, time.time(), current_effect)

def on_mouse_move(delta):
    global typing_energy
    typing_energy = min(1.0, typing_energy + abs(delta) * ENERGY_GAIN_MOVE)
    if typing_energy > 0.8 and current_effect in {6, 7}:
        now = time.time()
        if now - getattr(on_mouse_move, 'last_trig', 0) > 0.1:
            trigger_interactive(3, now, current_effect)
            on_mouse_move.last_trig = now

def input_listener():
    global running
    fds = []
    for path in sorted(glob.glob("/dev/input/event*")):
        try: fds.append(open(path, "rb"))
        except: pass
    if not fds:
        print("⚠️  Cannot open /dev/input (requires root)"); return
    print(f"  ✔ Listening on {len(fds)} input devices (keyboard + mouse + WMI)\n")
    while running:
        try: readable, _, _ = select.select(fds, [], [], 0.5)
        except: break
        for f in readable:
            try: data = f.read(INPUT_SIZE)
            except: continue
            if len(data) < INPUT_SIZE: continue
            _, _, ev_type, code, value = struct.unpack(INPUT_FMT, data)

            if ev_type == EV_KEY and value == 1:
                if code == 334:
                    switch_effect(+1)
                elif code == 335:
                    switch_effect(-1)
                elif code in BTN_MOUSE:
                    on_mouse_click()
                else:
                    on_key(code)
            elif ev_type == EV_REL:
                if code in (0, 1):
                    on_mouse_move(value)
    for f in fds:
        try: f.close()
        except: pass

# ══════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════
def _key_names(ks):
    nm = {15:"Tab", 70:"ScrLck", 67:"F9", 66:"F8", 119:"Pause", 148:"NitroSense", 149:"PredatorSense"}
    return " / ".join(nm.get(k, str(k)) for k in sorted(ks))

def print_banner():
    W = 66
    print("\n" + "═" * W)
    print("  🎹  ACER PREDATOR — SMART RGB DAEMON (v2)  🎹".center(W))
    print(f"  {FPS} FPS · Lerp smoothing · Mouse & Keyboard".center(W))
    print("═" * W)
    print("  Effects:")
    for i in range(len(EFFECT_NAMES)):
        m = "▶" if i == current_effect else " "
        print(f"  {m} [{i}] {EFFECT_NAMES[i]}")
    print("═" * W)
    print(f"  [{_key_names(SWITCH_KEY_NEXT)}] = Cycle effect | Ctrl+C = Quit")
    print("═" * W + "\n")

def main():
    global running
    print_banner()
    hw_init()
    threading.Thread(target=led_engine,     daemon=True).start()
    threading.Thread(target=input_listener, daemon=True).start()
    try:
        while running: time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    running = False
    time.sleep(0.15)
    print("\n⏹️  Turning off LEDs…")
    hw_off()
    hw_close()
    print("✅  Goodbye!")

if __name__ == "__main__":
    main()
