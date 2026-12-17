"""Button press classification and exponential brightness ramping for TreePuzzle_V1."""

import math

from logger import log
import store
from treeboard import NUM_NODES

LONG_PRESS_S = 1.2
BRIGHTNESS_MIN = 0.01
BRIGHTNESS_MAX = 0.8 # WS2812 have max rating of 60mA --> x10 = 600mA on full brightnesss > default usb 500mA
BRIGHTNESS_RAMP_RATE = 1.1  # Exponential rate (1/s): finer control at low brightness
BRIGHTNESS_LOG_INTERVAL_S = 0.25

FN_MODE = 0
FN_BRI_DOWN = 1
FN_BRI_UP = 2
BTN_SPEED_DOWN = 3  # SW6 (LVL 1)
BTN_ANIM_COLOR = 4  # SW5 (LVL 2)
BTN_SPEED_UP = 5    # SW4 (LVL 3)


class ButtonPoller:
    """Polls TreeBoard key events and classifies short vs long presses."""

    def __init__(self, tree, long_press_s=LONG_PRESS_S):
        self.tree = tree
        self.long_press_s = float(long_press_s)
        self._press_start = [None] * NUM_NODES
        self._long_fired = [False] * NUM_NODES

    def is_long_held(self, node_index):
        return self._long_fired[node_index]

    def any_held(self):
        return any(s is not None for s in self._press_start)

    def poll(self, now):
        actions = []

        for event in self.tree.poll_events():
            idx = event.key_number
            spec = self.tree.node(idx)
            if event.pressed:
                self._press_start[idx] = now
                self._long_fired[idx] = False
                log("BUTTON", "DOWN  node={} ({}/{})".format(idx, spec.button_ref, spec.led_ref))
            elif event.released:
                started = self._press_start[idx]
                already_long = self._long_fired[idx]
                self._press_start[idx] = None
                self._long_fired[idx] = False
                held = (now - started) if started is not None else 0.0
                log("BUTTON", "UP    node={} ({}/{}) held={:.3f}s".format(idx, spec.button_ref, spec.led_ref, held))
                if started is not None and not already_long:
                    if held >= self.long_press_s:
                        log("BUTTON", "LONG  node={} ({}/{}) held={:.3f}s".format(idx, spec.button_ref, spec.led_ref, held))
                        actions.append(("long", idx))
                    else:
                        log("BUTTON", "SHORT node={} ({}/{}) held={:.3f}s".format(idx, spec.button_ref, spec.led_ref, held))
                        actions.append(("short", idx))

        for idx in range(NUM_NODES):
            started = self._press_start[idx]
            if started is not None and not self._long_fired[idx]:
                held = now - started
                if held >= self.long_press_s:
                    self._long_fired[idx] = True
                    spec = self.tree.node(idx)
                    log("BUTTON", "LONG  node={} ({}/{}) held={:.3f}s".format(idx, spec.button_ref, spec.led_ref, held))
                    actions.append(("long", idx))

        return actions


class BrightnessRamp:
    """Continuously ramps LED brightness exponentially while BRI-/BRI+ is held."""

    def __init__(self, tree):
        self.tree = tree
        self._ramping = False
        self._ramp_start = tree.leds.brightness
        self._last_logged = tree.leds.brightness
        self._log_timer = 0.0
        self._at_limit = False

    def update(self, dt, poller):
        # bri_dir: 1: birghter, -1: darker, 0: no change
        bri_dir = (1 if poller.is_long_held(FN_BRI_UP) else 0) - (1 if poller.is_long_held(FN_BRI_DOWN) else 0)
        current = self.tree.leds.brightness

        # no change
        if bri_dir == 0:
            if self._ramping:
                if abs(current - self._last_logged) >= 0.001:
                    log("SETTING", "brightness: {:.3f} -> {:.3f}".format(self._last_logged, current))
                log("SETTING", "brightness ramp done: {:.3f} -> {:.3f}".format(self._ramp_start, current))
                store.set_brightness(current)
                self._ramping = False
                self._at_limit = False
            return

        if not self._ramping:
            self._ramping = True
            self._ramp_start = current
            self._last_logged = current
            self._log_timer = 0.0
            self._at_limit = False

        new_b = max(BRIGHTNESS_MIN, current) * math.exp(bri_dir * BRIGHTNESS_RAMP_RATE * dt)
        new_b = max(BRIGHTNESS_MIN, min(BRIGHTNESS_MAX, new_b))

        if new_b != current:
            self.tree.leds.raw.brightness = new_b
            self.tree.leds.show()

        self._log_timer += dt
        if self._log_timer >= BRIGHTNESS_LOG_INTERVAL_S and abs(new_b - self._last_logged) >= 0.005:
            log("SETTING", "brightness: {:.3f} -> {:.3f}".format(self._last_logged, new_b))
            self._last_logged = new_b
            self._log_timer = 0.0

        at_min = bri_dir < 0 and new_b <= BRIGHTNESS_MIN
        at_max = bri_dir > 0 and new_b >= BRIGHTNESS_MAX
        if at_min or at_max:
            if not self._at_limit:
                if abs(new_b - self._last_logged) >= 0.001:
                    log("SETTING", "brightness: {:.3f} -> {:.3f}".format(self._last_logged, new_b))
                    self._last_logged = new_b
                log("SETTING", "brightness at {} limit ({:.2f})".format("min" if at_min else "max", new_b))
                self._at_limit = True
        else:
            self._at_limit = False
