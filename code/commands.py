"""Serial command dispatcher for TreeController"""

import microcontroller

from input_ctrl import BRIGHTNESS_MAX, BRIGHTNESS_MIN
from logger import log
from modes import Mode
import store
from treeboard import NUM_NODES


def parse_color(token):
    """Parse ``r,g,b`` into a clamped (R, G, B) tuple."""
    parts = token.split(",")
    if len(parts) == 3:
        return tuple(max(0, min(255, int(p))) for p in parts)
    raise ValueError("invalid color: " + token)


def handle_command(ctrl, parts):
    """Execute a parsed ``[CMD]`` token list on ``ctrl``. Returns error string or None."""
    head = parts[0].lower()
    sub = parts[1].lower() if len(parts) > 1 else ""

    if head == "reboot":
        log("CMD", "reboot requested")
        microcontroller.reset()
        return None

    if head != "set" or len(parts) < 3:
        return "unknown command: " + " ".join(parts)

    try:
        if sub == "mode":
            target = parts[2].lower()
            if not Mode.is_valid(target):
                return "invalid mode: " + target
            ctrl.switch_mode(target)
            return None

        if sub == "speed":
            ctrl.set_anim_speed(float(parts[2]))
            return None

        if sub == "brightness":
            raw = parts[2].strip()
            val = float(raw[:-1]) / 100.0 if raw.endswith("%") else float(raw)
            clamped = max(BRIGHTNESS_MIN, min(BRIGHTNESS_MAX, val))
            ctrl.tree.leds.brightness = clamped
            ctrl.tree.leds.show()
            store.set_brightness(clamped)
            return None

        if sub == "game":
            raw_state = parts[3].strip() if len(parts) >= 4 else parts[2].strip()
            states = [int(x) for x in raw_state.split(",")] if "," in raw_state else [int(ch) for ch in raw_state]
            ctrl.set_game_state(states)
            return None

        if sub == "leds":
            ctrl.set_manual_leds([parse_color(parts[2])] * NUM_NODES, "leds=" + parts[2])
            return None

        if sub == "led" and len(parts) >= 4:
            idx = int(parts[2])
            if not (0 <= idx < NUM_NODES):
                return "led index out of range (0..9)"
            rgb = parse_color(parts[3])
            frame = list(ctrl.current_frame)
            frame[idx] = rgb
            ctrl.set_manual_leds(frame, "led[{}]={}".format(idx, rgb))
            return None
    except ValueError as exc:
        return str(exc)

    return "unknown command: " + " ".join(parts)
