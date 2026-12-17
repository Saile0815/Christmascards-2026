"""Main TreePuzzle_V1 state machine coordinating modes, animations, fades, and input."""

import math
import random
import time

from animations import (
    TWO_PI,
    BlinkAnimation,
    ColorFade,
    CornerSweepAnimation,
    FillAnimation,
    GravityAnimation,
    ModeTransition,
    PulseAnimation,
    RainbowAnimation,
    RingChaserAnimation,
    RippleAnimation,
    SparkleAnimation,
    WaveAnimation,
    WindmillAnimation,
    blend_color,
)
from commands import handle_command as _dispatch_cmd
from game import TreeGame
from input_ctrl import (
    BTN_ANIM_COLOR,
    BTN_SPEED_DOWN,
    BTN_SPEED_UP,
    FN_BRI_DOWN,
    FN_BRI_UP,
    FN_MODE,
    LONG_PRESS_S,
    BrightnessRamp,
    ButtonPoller,
)
from logger import log
from modes import Mode
from rainbowio import colorwheel
import store
import telemetry
from treeboard import NUM_NODES

FRAME_DELAY = 1.0 / 100.0 # target 100 fps / 10 ms frame times
BOOT_FADE_S = 2.0
GAME_FADE_S = 0.5
IDLE_TO_CYCLE_S = 60.0
CYCLE_DURATION_S = 20.0
CYCLE_BLEND_S = 1.0
ANIM_SPEED_MIN = 0.1
ANIM_SPEED_MAX = 5.0
ANIM_SPEED_STEP = 1.25

FN_DIRECT_MODE = {
    3: (Mode.LVL_1,),
    4: (Mode.LVL_2,),
    5: (Mode.LVL_3,),
    6: (Mode.PULSE, Mode.RAINBOW, Mode.RIPPLE),
    7: (Mode.CASCADE, Mode.FILL, Mode.GRAVITY),
    8: (Mode.SPARKLE, Mode.TWINKLE),
    9: (Mode.RING, Mode.SWEEP, Mode.WINDMILL),
}

STATE_ACTIVE = "active"
STATE_TRANSITION = "transition"
STATE_CELEBRATE = "celebrate"
STATE_FAIL = "fail"
STATE_MANUAL = "manual"


class TreeController:

    def __init__(
        self,
        tree,
        start_mode=Mode.LVL_1,
        long_press_s=LONG_PRESS_S,
        boot_fade_s=BOOT_FADE_S,
        idle_to_cycle_s=IDLE_TO_CYCLE_S,
        cycle_duration_s=CYCLE_DURATION_S,
    ):
        self.tree = tree
        self.poller = ButtonPoller(tree, long_press_s=long_press_s)
        self.bri_ramp = BrightnessRamp(tree)
        self.game = TreeGame(tree)
        self._animations = {
            Mode.PULSE: PulseAnimation(tree.nodes),
            Mode.RAINBOW: RainbowAnimation(tree.nodes),
            Mode.RIPPLE: RippleAnimation(tree.nodes),
            Mode.CASCADE: WaveAnimation(tree.nodes),
            Mode.FILL: FillAnimation(tree.nodes),
            Mode.GRAVITY: GravityAnimation(tree.nodes),
            Mode.SPARKLE: SparkleAnimation(
                tree.nodes, spawn_rate=2.2, min_duration_s=0.35, max_duration_s=0.80, max_active=2
            ),
            Mode.TWINKLE: SparkleAnimation(
                tree.nodes, spawn_rate=11.0, min_duration_s=0.9, max_duration_s=2.0
            ),
            Mode.RING: RingChaserAnimation(tree.nodes),
            Mode.SWEEP: CornerSweepAnimation(tree.nodes),
            Mode.WINDMILL: WindmillAnimation(tree.nodes),
        }

        self.mode = start_mode
        self.state = STATE_ACTIVE
        self.next_mode = None
        self.transition = None
        self.celebration = None
        self.fail_anim = None
        self.game_fade = None
        self._pending_celebrate = False
        self._pending_fail = False
        self.current_frame = [(0, 0, 0)] * NUM_NODES

        self._trans_direction = math.pi / 2.0
        self._trans_hue = 85.0

        self.idle_to_cycle_s = float(idle_to_cycle_s)
        self.cycle_duration_s = float(cycle_duration_s)
        self.anim_speed = 1.0
        self._idle_s = 0.0
        self._cycle_idx = 0
        self._cycle_elapsed = 0.0
        self._cycle_prev_mode = None
        self._cycle_blend = 0.0

        log(
            "SETTING",
            "init brightness={:.2f} auto_write={} debounce_s={:.3f} long_press_s={:.2f}".format(
                self.tree.leds.brightness,
                self.tree.leds.auto_write,
                self.tree.debounce_time,
                self.poller.long_press_s,
            ),
        )
        dark_frame = [(0, 0, 0)] * NUM_NODES
        self._render(dark_frame, force=True)
        initial_frame = self._prepare_mode(start_mode)
        if boot_fade_s > 0.0 and start_mode not in self._animations:
            self.game_fade = ColorFade(dark_frame, initial_frame, duration_s=boot_fade_s)
        else:
            self._render(initial_frame)
        log("STATE", "init mode={} state={}".format(self.mode, self.state))
        telemetry.init()
        telemetry.emit_boot(mode=self.mode)

    def _set_state(self, new_state, detail=""):
        old = self.state
        self.state = new_state
        if detail:
            log("STATE", "{} -> {} ({})".format(old, new_state, detail))
        else:
            log("STATE", "{} -> {}".format(old, new_state))

    def clear_overlays(self):
        self.transition = None
        self.celebration = None
        self.fail_anim = None
        self.game_fade = None
        self._pending_celebrate = False
        self._pending_fail = False

    def _render(self, frame, force=False):
        if not force and frame == self.current_frame:
            return
        self.current_frame = frame
        self.tree.leds.set_frame(frame)

    def set_anim_speed(self, value):
        old = self.anim_speed
        self.anim_speed = max(ANIM_SPEED_MIN, min(ANIM_SPEED_MAX, round(float(value), 3)))
        log("SETTING", "anim_speed: {:.2f}x -> {:.2f}x".format(old, self.anim_speed))

    def set_game_state(self, states):
        self.clear_overlays()
        self.mode = Mode.LVL_1
        self.game.reset(start_state=states)
        self._set_state(STATE_ACTIVE, "cmd set game")
        self._render(self.game.get_colors())

    def set_manual_leds(self, frame, detail):
        self.clear_overlays()
        self._set_state(STATE_MANUAL, detail)
        self._render(frame)

    def _prepare_mode(self, mode):
        if mode == Mode.LVL_1:
            self.game.reset(scramble_moves=2)
            return self.game.get_colors()
        if mode == Mode.LVL_2:
            self.game.reset(scramble_moves=7)
            return self.game.get_colors()
        if mode == Mode.LVL_3:
            self.game.reset(scramble_moves=7, limit_moves=True)
            return self.game.get_colors()
        if mode == Mode.CYCLE:
            self._cycle_idx = 0
            self._cycle_elapsed = 0.0
            self._cycle_prev_mode = None
            self._cycle_blend = 0.0
            self._animations[Mode.ANIMATION_MODES[0]].reset()
            return [(0, 0, 0)] * NUM_NODES
        if mode in self._animations:
            self._animations[mode].reset()
            return [(0, 0, 0)] * NUM_NODES
        raise ValueError("Unknown mode: " + str(mode))

    def switch_mode(self, target_mode):
        self.clear_overlays()
        self._idle_s = 0.0
        to_colors = self._prepare_mode(target_mode)
        direction = self._trans_direction
        hue = self._trans_hue
        self.transition = ModeTransition(
            self.tree.nodes,
            from_colors=list(self.current_frame),
            to_colors=to_colors,
            wave_color=colorwheel(hue),
            direction=direction,
        )
        self._trans_direction = (direction + math.radians(70.0)) % TWO_PI
        self._trans_hue = (hue + 67.0) % 256.0
        self.next_mode = target_mode
        log(
            "TRANS",
            "start phase={} ({} -> {}, dir={:.0f}deg, hue={:.0f})".format(
                self.transition.phase, self.mode, target_mode, math.degrees(direction), hue
            ),
        )
        self._set_state(STATE_TRANSITION, "{} -> {}".format(self.mode, target_mode))

    def handle_command(self, parts):
        return _dispatch_cmd(self, parts)

    def handle_press(self, kind, node_index):
        if kind == "long":
            if node_index in (FN_BRI_DOWN, FN_BRI_UP):
                return
            if self.state == STATE_TRANSITION:
                log("BUTTON", "ignored long node={} (in transition)".format(node_index))
                return
            if node_index == FN_MODE:
                self.switch_mode(Mode.LVL_1 if self.mode == Mode.CYCLE else Mode.CYCLE)
                return
            if node_index in FN_DIRECT_MODE:
                choices = FN_DIRECT_MODE[node_index]
                self.switch_mode(choices[random.randrange(len(choices))])
                return

        if kind == "short":
            if self.state == STATE_TRANSITION or self._pending_celebrate or self._pending_fail:
                log("BUTTON", "ignored short node={} (busy)".format(node_index))
                return
            if self.state == STATE_ACTIVE and self.mode in Mode.GAME_MODES:
                result = self.game.press(node_index)
                self.game_fade = ColorFade(
                    self.current_frame, self.game.get_colors(), duration_s=GAME_FADE_S
                )
                if result is True:
                    self._pending_celebrate = True
                    store.record_win(self.mode, self.game.moves)
                    telemetry.emit_win(self.mode, self.game.moves)
                elif result is False:
                    self._pending_fail = True
                    telemetry.emit_fail(self.mode, self.game.moves, self.game.maxmoves)
            elif self.state == STATE_ACTIVE and (self.mode in self._animations or self.mode == Mode.CYCLE):
                if node_index == BTN_SPEED_DOWN:
                    self.set_anim_speed(self.anim_speed / ANIM_SPEED_STEP)
                elif node_index == BTN_SPEED_UP:
                    self.set_anim_speed(self.anim_speed * ANIM_SPEED_STEP)
                elif node_index == BTN_ANIM_COLOR:
                    cur = Mode.ANIMATION_MODES[self._cycle_idx] if self.mode == Mode.CYCLE else self.mode
                    anim = self._animations[cur]
                    if hasattr(anim, "next_color"):
                        anim.next_color()
                        log("SETTING", "color changed ({})".format(cur))
                elif node_index == FN_MODE:
                    if self.mode == Mode.CYCLE:
                        self._cycle_elapsed = self.cycle_duration_s
                    else:
                        idx = Mode.ANIMATION_MODES.index(self.mode)
                        self.switch_mode(Mode.ANIMATION_MODES[(idx + 1) % len(Mode.ANIMATION_MODES)])
                else:
                    log("BUTTON", "ignored short node={} (mode={})".format(node_index, self.mode))

    def _update_cycle_mode(self, dt):
        self._cycle_elapsed += dt
        if self._cycle_elapsed >= self.cycle_duration_s:
            self._cycle_elapsed = 0.0
            self._cycle_prev_mode = Mode.ANIMATION_MODES[self._cycle_idx]
            self._cycle_idx = (self._cycle_idx + 1) % len(Mode.ANIMATION_MODES)
            next_anim = Mode.ANIMATION_MODES[self._cycle_idx]
            self._animations[next_anim].reset()
            self._cycle_blend = CYCLE_BLEND_S
            log("STATE", "cycle -> {}".format(next_anim))

        anim_dt = dt * self.anim_speed
        frame = self._animations[Mode.ANIMATION_MODES[self._cycle_idx]].update(anim_dt)
        if self._cycle_prev_mode is not None and self._cycle_blend > 0.0:
            prev_frame = self._animations[self._cycle_prev_mode].update(anim_dt)
            self._cycle_blend = max(0.0, self._cycle_blend - dt)
            t = 1.0 - (self._cycle_blend / CYCLE_BLEND_S)
            frame = [blend_color(a, b, t) for a, b in zip(prev_frame, frame)]
            if self._cycle_blend <= 0.0:
                self._cycle_prev_mode = None
        return frame

    def step(self, dt, now):
        telemetry.tick(now, mode=self.mode, leds=self.current_frame, on_command=self.handle_command)
        actions = self.poller.poll(now)
        for kind, node_index in actions:
            self.handle_press(kind, node_index)

        if actions or self.poller.any_held():
            self._idle_s = 0.0
        elif (
            self.state == STATE_ACTIVE
            and self.mode in (Mode.LVL_1, Mode.LVL_2)
            and not self._pending_celebrate
            and not self._pending_fail
        ):
            self._idle_s += dt
            if self._idle_s >= self.idle_to_cycle_s:
                self._idle_s = 0.0
                log("STATE", "idle {:.0f}s in {} -> {}".format(self.idle_to_cycle_s, self.mode, Mode.CYCLE))
                self.switch_mode(Mode.CYCLE)

        self.bri_ramp.update(dt, self.poller)

        if self.state == STATE_MANUAL:
            return
        if self.state == STATE_TRANSITION:
            self._render(self.transition.update(dt))
            if self.transition.done:
                self.mode = self.next_mode
                self.next_mode = None
                self.transition = None
                store.set_last_mode(self.mode)
                self._set_state(STATE_ACTIVE, "mode={}".format(self.mode))
        elif self.state == STATE_CELEBRATE:
            self._render(self.celebration.update(dt))
            if self.celebration.done:
                self.celebration = None
                self.switch_mode(self.mode)
        elif self.state == STATE_FAIL:
            self._render(self.fail_anim.update(dt))
            if self.fail_anim.done:
                self.fail_anim = None
                self.switch_mode(self.mode)
        elif self.mode == Mode.CYCLE:
            self._render(self._update_cycle_mode(dt))
        elif self.mode in self._animations:
            self._render(self._animations[self.mode].update(dt * self.anim_speed))
        elif self.game_fade is not None:
            self._render(self.game_fade.update(dt))
            if self.game_fade.done:
                self.game_fade = None
                if self._pending_celebrate:
                    self._pending_celebrate = False
                    self.celebration = WaveAnimation(
                        self.tree.nodes, speed_mm_s=155.0, pause_s=0.15, start_hue=85.0, max_waves=3
                    )
                    self._set_state(STATE_CELEBRATE, "solved {} in {} moves".format(self.mode, self.game.moves))
                elif self._pending_fail:
                    self._pending_fail = False
                    self.fail_anim = BlinkAnimation(NUM_NODES, color=(255, 0, 0), blinks=3)
                    self._set_state(
                        STATE_FAIL,
                        "failed {} in {}/{} moves".format(self.mode, self.game.moves, self.game.maxmoves),
                    )

    def run(self):
        """Run the main 60 FPS controller loop with deadline-based frame pacing."""
        last_time = time.monotonic()
        next_frame = last_time + FRAME_DELAY
        while True:
            now = time.monotonic()
            dt = now - last_time
            last_time = now
            self.step(dt, now)
            after = time.monotonic()
            telemetry.record_work(after - now)
            remaining = next_frame - after
            if remaining > 0.0:
                time.sleep(remaining)
                next_frame += FRAME_DELAY
            else:
                next_frame = after + FRAME_DELAY
