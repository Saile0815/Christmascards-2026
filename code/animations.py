"""
LED animations, cross-fades, and mode transitions  TreePuzzle
"""

import math
import random

from logger import log
from rainbowio import colorwheel

TWO_PI = 2.0 * math.pi
CENTER_X = 0.0
CENTER_Y = 39.75
TREE_RADIUS_MM = 50.0  # Covers max LED distance (~49.35 mm) from tree center


def to_rgb(color):
    """Normalize a 24-bit int or (R, G, B) tuple into an integer (R, G, B) tuple."""
    if isinstance(color, int):
        return ((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF)
    return (int(color[0]), int(color[1]), int(color[2]))


def scale_color(color, factor):
    """Scale an RGB color by ``factor`` clamped to [0.0, 1.0]."""
    if factor <= 0.0:
        return (0, 0, 0)
    if factor >= 1.0:
        return to_rgb(color)
    r, g, b = to_rgb(color)
    return (int(r * factor), int(g * factor), int(b * factor))


def blend_color(c1, c2, t):
    """Linearly interpolate from RGB color ``c1`` to ``c2`` with ``t`` in [0.0, 1.0]."""
    if t <= 0.0:
        return to_rgb(c1)
    if t >= 1.0:
        return to_rgb(c2)
    r1, g1, b1 = to_rgb(c1)
    r2, g2, b2 = to_rgb(c2)
    inv = 1.0 - t
    return (
        int(r1 * inv + r2 * t),
        int(g1 * inv + g2 * t),
        int(b1 * inv + b2 * t),
    )


def centered_positions(nodes):
    """Precompute 2D (dx, dy) mm offsets relative to the tree center."""
    return tuple(
        (node.pos_mm[0] - CENTER_X, node.pos_mm[1] - CENTER_Y)
        for node in nodes
    )


class ColorFade:

    def __init__(self, from_colors, to_colors, *, duration_s=0.5):
        self._from = [to_rgb(c) for c in from_colors]
        self._to = [to_rgb(c) for c in to_colors]
        self._duration = max(0.0, float(duration_s))
        self._elapsed = 0.0
        self.done = (self._duration <= 0.0) or (self._from == self._to)

    def update(self, dt):
        if self.done:
            return list(self._to)

        self._elapsed += dt
        if self._elapsed >= self._duration:
            self.done = True
            return list(self._to)

        p = self._elapsed / self._duration
        t = p * p * (3.0 - 2.0 * p)  # Smoothstep easing
        return [blend_color(a, b, t) for a, b in zip(self._from, self._to)]


class BlinkAnimation:

    def __init__(
        self,
        num_nodes,
        *,
        color=(255, 0, 0),
        blinks=3,
        on_s=0.22,
        off_s=0.18,
    ):
        self._count = int(num_nodes)
        self._rgb = to_rgb(color)
        self._blinks = max(1, int(blinks))
        self._on_s = max(0.01, float(on_s))
        self._off_s = max(0.01, float(off_s))
        self._period = self._on_s + self._off_s
        self._total = self._blinks * self._period
        self._elapsed = 0.0
        self.done = False

    def update(self, dt):
        if self.done:
            return [(0, 0, 0)] * self._count

        self._elapsed += dt
        if self._elapsed >= self._total:
            self.done = True
            return [(0, 0, 0)] * self._count

        in_cycle = self._elapsed % self._period
        if in_cycle < self._on_s:
            return [self._rgb] * self._count
        return [(0, 0, 0)] * self._count


class WaveAnimation:

    def __init__(
        self,
        nodes,
        *,
        half_width_mm=24.0,
        speed_mm_s=115.0,
        pause_s=0.6,
        dir_step_deg=70.0,
        hue_step=67.0,
        start_direction=math.pi / 2.0,
        start_hue=0.0,
        max_waves=None,
    ):
        self._coords = centered_positions(nodes)
        self._count = len(self._coords)
        self._half_width = float(half_width_mm)
        self._speed = float(speed_mm_s)
        self._pause_s = float(pause_s)
        self._dir_step = math.radians(dir_step_deg)
        self._hue_step = float(hue_step)
        self._start_direction = float(start_direction)
        self._start_hue = float(start_hue)
        self._max_waves = max_waves

        self._start_pos = -(TREE_RADIUS_MM + self._half_width)
        self._end_pos = TREE_RADIUS_MM + self._half_width
        self.reset()

    def reset(self):
        self.wave_pos = self._start_pos
        self.pause_remaining = 0.0
        self.waves_completed = 0
        self.direction = self._start_direction
        self.hue = self._start_hue
        self.wave_color = to_rgb(colorwheel(self.hue))

    @property
    def done(self):
        return self._max_waves is not None and self.waves_completed >= self._max_waves

    def next_color(self):
        self.hue = (self.hue + self._hue_step) % 256.0
        self.wave_color = to_rgb(colorwheel(self.hue))

    def _start_next_wave(self):
        self.wave_pos = self._start_pos
        self.direction = (self.direction + self._dir_step) % TWO_PI
        self.hue = (self.hue + self._hue_step) % 256.0
        self.wave_color = to_rgb(colorwheel(self.hue))
        log(
            "ANIM",
            "wave #{} dir={:.0f}deg hue={:.0f}".format(
                self.waves_completed + 1,
                math.degrees(self.direction),
                self.hue,
            ),
        )

    def update(self, dt):
        if self.done:
            return [(0, 0, 0)] * self._count

        if self.pause_remaining > 0.0:
            self.pause_remaining -= dt
            if self.pause_remaining <= 0.0:
                self._start_next_wave()
            return [(0, 0, 0)] * self._count

        self.wave_pos += self._speed * dt
        if self.wave_pos > self._end_pos:
            self.waves_completed += 1
            if self.done:
                log("ANIM", "wave complete ({} waves)".format(self.waves_completed))
                return [(0, 0, 0)] * self._count
            self.pause_remaining = self._pause_s
            return [(0, 0, 0)] * self._count

        cos_d = math.cos(self.direction)
        sin_d = math.sin(self.direction)
        frame = [(0, 0, 0)] * self._count

        for i in range(self._count):
            dx, dy = self._coords[i]
            dist = (dx * cos_d + dy * sin_d) - self.wave_pos
            if abs(dist) < self._half_width:
                t = 0.5 * (1.0 + math.cos(math.pi * dist / self._half_width))
                frame[i] = scale_color(self.wave_color, t * t)

        return frame


class SparkleAnimation:

    _PALETTES = (
        None,  # Default: rainbow + warm gold
        ((255, 200, 60), (255, 240, 180), (255, 160, 20)),  # Warm gold / white
        ((255, 20, 20), (20, 220, 40), (255, 200, 60)),     # Festive red / green / gold
        ((80, 180, 255), (200, 235, 255), (40, 80, 255)),   # Icy blue / white
    )

    def __init__(
        self,
        nodes,
        *,
        spawn_rate=5.0,
        min_duration_s=0.45,
        max_duration_s=1.05,
        max_active=None,
    ):
        self._count = len(nodes)
        self._spawn_interval = 1.0 / max(0.1, float(spawn_rate))
        self._min_dur = float(min_duration_s)
        self._max_dur = float(max_duration_s)
        self._max_active = max_active
        self.reset()

    def reset(self):
        self._active = [None] * self._count
        self._spawn_acc = self._spawn_interval
        self._palette_idx = 0

    def _pick_color(self):
        palette = self._PALETTES[self._palette_idx]
        if palette is not None:
            return palette[random.randrange(len(palette))]
        if random.randrange(3) == 0:
            return (255, 200, 60)  # Warm gold accent
        return to_rgb(colorwheel(random.randrange(256)))

    def next_color(self):
        self._palette_idx = (self._palette_idx + 1) % len(self._PALETTES)
        for slot in self._active:
            if slot is not None:
                slot[2] = self._pick_color()

    def _spawn_one(self):
        idle = [i for i, slot in enumerate(self._active) if slot is None]
        if not idle:
            return
        if self._max_active is not None and (self._count - len(idle)) >= self._max_active:
            return
        idx = idle[random.randrange(len(idle))]
        dur = random.uniform(self._min_dur, self._max_dur)
        self._active[idx] = [0.0, dur, self._pick_color()]

    def update(self, dt):
        self._spawn_acc += dt
        while self._spawn_acc >= self._spawn_interval:
            self._spawn_acc -= self._spawn_interval
            self._spawn_one()

        frame = [(0, 0, 0)] * self._count
        for i in range(self._count):
            slot = self._active[i]
            if slot is None:
                continue
            slot[0] += dt
            if slot[0] >= slot[1]:
                self._active[i] = None
                continue
            pulse = math.sin(math.pi * slot[0] / slot[1])
            frame[i] = scale_color(slot[2], pulse * pulse)
        return frame


class PulseAnimation:

    def __init__(self, nodes, *, breath_speed=1.9, hue_speed=24.0, gamma=2.2):
        self._count = len(nodes)
        self._breath_speed = float(breath_speed)
        self._hue_speed = float(hue_speed)
        self._gamma = float(gamma)
        self.reset()

    def reset(self):
        self._phase = 0.0
        self._hue = float(random.randrange(256))

    def next_color(self):
        self._hue = (self._hue + 43.0) % 256.0

    def update(self, dt):
        self._phase = (self._phase + self._breath_speed * dt) % TWO_PI
        self._hue = (self._hue + self._hue_speed * dt) % 256.0
        raw = 0.5 * (1.0 - math.cos(self._phase))
        level = raw ** self._gamma
        color = scale_color(colorwheel(self._hue), level)
        return [color] * self._count


class RainbowAnimation:

    def __init__(self, nodes, *, hue_speed=36.0, spread=1.4):
        # Spatial hue offset per LED so the rainbow flows diagonally up the tree
        self._offsets = tuple(
            (n.pos_mm[1] * spread + n.pos_mm[0] * 0.6) for n in nodes
        )
        self._hue_speed = float(hue_speed)
        self.reset()

    def reset(self):
        self._hue = float(random.randrange(256))

    def next_color(self):
        self._hue = (self._hue + 43.0) % 256.0

    def update(self, dt):
        self._hue = (self._hue + self._hue_speed * dt) % 256.0
        return [to_rgb(colorwheel((self._hue + off) % 256.0)) for off in self._offsets]


class RingChaserAnimation:

    OUTER_RING = (0, 2, 5, 9, 8, 7, 6, 3, 1)

    def __init__(self, nodes, *, speed_leds_s=6.5, lead_len=0.75, trail_len=3.2):
        self._count = len(nodes)
        self._ring_len = len(RingChaserAnimation.OUTER_RING)
        self._speed = float(speed_leds_s)
        self._lead_len = float(lead_len)
        self._trail_len = float(trail_len)
        self.reset()

    def reset(self):
        self._pos = 0.0
        self._dir = 1 if random.randrange(2) == 0 else -1
        self.hue = random.randrange(256)
        self.color = to_rgb(colorwheel(self.hue))

    def next_color(self):
        self.hue = (self.hue + random.randrange(40, 216)) % 256
        self.color = to_rgb(colorwheel(self.hue))

    def update(self, dt):
        self._pos = (self._pos + self._dir * self._speed * dt) % self._ring_len
        frame = [(0, 0, 0)] * self._count
        for ring_i, node_i in enumerate(RingChaserAnimation.OUTER_RING):
            if self._dir > 0:
                lag = (self._pos - ring_i) % self._ring_len
            else:
                lag = (ring_i - self._pos) % self._ring_len
            ahead = self._ring_len - lag
            if lag < self._trail_len:
                t = 1.0 - (lag / self._trail_len)
                frame[node_i] = scale_color(self.color, t * t)
            elif ahead < self._lead_len:
                t = 1.0 - (ahead / self._lead_len)
                frame[node_i] = scale_color(self.color, t * t)
        return frame


class CornerSweepAnimation:

    # (pivot_node, start_target_node, end_target_node)
    _PHASES = (
        (0, 6, 9),  # / -> \ pivoting around top corner (0)
        (9, 0, 6),  # \ -> _ pivoting around bottom-right corner (9)
        (6, 9, 0),  # _ -> / pivoting around bottom-left corner (6)
    )

    def __init__(self, nodes, *, sweep_s=1.0, hold_s=0.18, beam_width_mm=12.0):
        self._pos_mm = tuple(n.pos_mm for n in nodes)
        self._count = len(nodes)
        self._sweep_s = float(sweep_s)
        self._hold_s = float(hold_s)
        self._beam_width = float(beam_width_mm)

        # Precompute (pivot_idx, start_angle, delta_angle) for each corner transition
        self._phase_angles = []
        for pivot, start_n, end_n in self._PHASES:
            px, py = self._pos_mm[pivot]
            a0 = math.atan2(self._pos_mm[start_n][1] - py, self._pos_mm[start_n][0] - px)
            a1 = math.atan2(self._pos_mm[end_n][1] - py, self._pos_mm[end_n][0] - px)
            da = (a1 - a0 + math.pi) % TWO_PI - math.pi
            self._phase_angles.append((pivot, a0, da))
        self.reset()

    def reset(self):
        self._phase_idx = 0
        self._elapsed = 0.0
        self.hue = random.randrange(256)
        self.color = to_rgb(colorwheel(self.hue))

    def next_color(self):
        self.hue = (self.hue + random.randrange(40, 216)) % 256
        self.color = to_rgb(colorwheel(self.hue))

    def update(self, dt):
        total_phase = self._hold_s + self._sweep_s
        self._elapsed += dt
        while self._elapsed >= total_phase:
            self._elapsed -= total_phase
            self._phase_idx = (self._phase_idx + 1) % len(self._phase_angles)

        pivot, a0, da = self._phase_angles[self._phase_idx]
        if self._elapsed <= self._hold_s:
            p = 0.0
        else:
            p = min(1.0, (self._elapsed - self._hold_s) / self._sweep_s)
        t = p * p * (3.0 - 2.0 * p)  # Smoothstep
        angle = a0 + da * t

        px, py = self._pos_mm[pivot]
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)

        frame = [(0, 0, 0)] * self._count
        for i, (nx, ny) in enumerate(self._pos_mm):
            if i == pivot:
                frame[i] = self.color
                continue
            dx = nx - px
            dy = ny - py
            along = dx * cos_a + dy * sin_a
            if along < -5.0:
                continue
            perp = abs(-dx * sin_a + dy * cos_a)
            if perp < self._beam_width:
                w = 1.0 - (perp / self._beam_width)
                frame[i] = scale_color(self.color, w * w)
        return frame


class FillAnimation:
    """Smoothly fades every LED on one-by-one from bottom-left to top, then off in order."""

    def __init__(
        self,
        nodes,
        *,
        step_s=0.25,
        fade_s=0.45,
        hold_on_s=0.45,
        hold_off_s=0.30,
        hue_step=67.0,
    ):
        # Bottom row to top, left to right: 6, 7, 8, 9, 3, 4, 5, 1, 2, 0
        self._order = tuple(
            n.index for n in sorted(nodes, key=lambda n: (n.pos_mm[1], n.pos_mm[0]))
        )
        self._count = len(self._order)
        self._step_s = float(step_s)
        self._fade_s = max(0.01, float(fade_s))
        self._hold_on_s = float(hold_on_s)
        self._hold_off_s = float(hold_off_s)
        self._hue_step = float(hue_step)
        phase_dur = (self._count - 1) * self._step_s + self._fade_s
        self._t_hold_on = phase_dur + self._hold_on_s
        self._cycle_total = self._t_hold_on + phase_dur + self._hold_off_s
        self.reset()

    def reset(self):
        self._elapsed = 0.0
        self.hue = float(random.randrange(256))
        self.color = to_rgb(colorwheel(self.hue))

    def next_color(self):
        self.hue = (self.hue + self._hue_step) % 256.0
        self.color = to_rgb(colorwheel(self.hue))

    def update(self, dt):
        self._elapsed += dt
        while self._elapsed >= self._cycle_total:
            self._elapsed -= self._cycle_total
            self.next_color()

        e = self._elapsed
        frame = [(0, 0, 0)] * self._count
        for seq_i, node_i in enumerate(self._order):
            start = seq_i * self._step_s
            if e < self._t_hold_on:
                p = (e - start) / self._fade_s
            else:
                p = 1.0 - (e - self._t_hold_on - start) / self._fade_s
            if p <= 0.0:
                continue
            if p >= 1.0:
                frame[node_i] = self.color
            else:
                frame[node_i] = scale_color(self.color, p * p)
        return frame


class RippleAnimation:
    """Expanding circular rings radiating smoothly outward from center (node 4)."""

    def __init__(self, nodes, *, speed_mm_s=48.0, ring_width_mm=30.0, pause_s=0.25, hue_step=67.0):
        self._count = len(nodes)
        cx, cy = nodes[4].pos_mm if self._count > 4 else (CENTER_X, CENTER_Y)
        self._dists = tuple(
            math.sqrt((n.pos_mm[0] - cx) ** 2 + (n.pos_mm[1] - cy) ** 2) for n in nodes
        )
        self._speed = float(speed_mm_s)
        self._ring_width = max(1.0, float(ring_width_mm))
        self._max_dist = max(self._dists) + self._ring_width
        self._pause_s = float(pause_s)
        self._hue_step = float(hue_step)
        self.reset()

    def reset(self):
        self.hue = float(random.randrange(256))
        self.color = to_rgb(colorwheel(self.hue))
        self._radius = -self._ring_width
        self._pause = 0.0

    def next_color(self):
        self.hue = (self.hue + self._hue_step) % 256.0
        self.color = to_rgb(colorwheel(self.hue))

    def update(self, dt):
        if self._pause > 0.0:
            self._pause -= dt
            if self._pause <= 0.0:
                self.next_color()
                self._radius = -self._ring_width
                self._pause = 0.0
            return [(0, 0, 0)] * self._count

        self._radius += self._speed * dt
        if self._radius > self._max_dist:
            self._pause = self._pause_s
            return [(0, 0, 0)] * self._count

        frame = [(0, 0, 0)] * self._count
        for i in range(self._count):
            d = abs(self._dists[i] - self._radius)
            if d < self._ring_width:
                t = 0.5 * (1.0 + math.cos(math.pi * d / self._ring_width))
                frame[i] = scale_color(self.color, t * t)
        return frame


class WindmillAnimation:
    """Symmetric glowing beam rotating smoothly at uniform angular speed around center LED (node 4)."""

    def __init__(self, nodes, *, angular_speed=2.2, beam_width_deg=38.0, hue_speed=18.0):
        self._count = len(nodes)
        self._hub = 4 if self._count > 4 else 0
        cx, cy = nodes[self._hub].pos_mm
        # Precompute each node's angle mod pi so every node lights for the exact same angular arc
        self._angles = tuple(
            None if i == self._hub else (math.atan2(n.pos_mm[1] - cy, n.pos_mm[0] - cx) % math.pi)
            for i, n in enumerate(nodes)
        )
        self._angular_speed = float(angular_speed)
        self._beam_width = max(0.05, math.radians(beam_width_deg))
        self._hue_speed = float(hue_speed)
        self.reset()

    def reset(self):
        self._angle = 0.0
        self.hue = float(random.randrange(256))
        self.color = to_rgb(colorwheel(self.hue))

    def next_color(self):
        self.hue = (self.hue + 43.0) % 256.0
        self.color = to_rgb(colorwheel(self.hue))

    def update(self, dt):
        self._angle = (self._angle + self._angular_speed * dt) % math.pi
        self.hue = (self.hue + self._hue_speed * dt) % 256.0
        self.color = to_rgb(colorwheel(self.hue))

        frame = [(0, 0, 0)] * self._count
        frame[self._hub] = self.color
        for i, node_ang in enumerate(self._angles):
            if node_ang is None:
                continue
            diff = abs(node_ang - self._angle)
            if diff > math.pi * 0.5:
                diff = math.pi - diff
            if diff < self._beam_width:
                w = 0.5 * (1.0 + math.cos(math.pi * diff / self._beam_width))
                frame[i] = scale_color(self.color, w * w)
        return frame


class GravityAnimation:
    """Plinko-style drops fall from top (0) down random branches, stack up, then drain."""

    _CHILDREN = (
        (1, 2),
        (3, 4),
        (4, 5),
        (6, 7),
        (7, 8),
        (8, 9),
        (),
        (),
        (),
        (),
    )

    def __init__(
        self,
        nodes,
        *,
        fall_speed=5.2,
        lead_len=0.85,
        trail_len=1.1,
        hold_full_s=0.55,
        drain_s=0.90,
        pause_s=0.25,
        drop_hue_step=16.0,
    ):
        self._rows = tuple(n.row for n in nodes)
        self._count = len(nodes)
        self._fall_speed = max(0.2, float(fall_speed))
        self._lead = max(0.1, float(lead_len))
        self._trail = max(0.1, float(trail_len))
        self._hold_full_s = float(hold_full_s)
        self._drain_s = max(0.05, float(drain_s))
        self._pause_s = float(pause_s)
        self._drop_hue_step = float(drop_hue_step)
        self.reset()

    def _spawn_drop(self):
        path = [0]
        curr = 0
        while True:
            open_kids = [c for c in self._CHILDREN[curr] if self._settled[c] is None]
            if not open_kids:
                break
            curr = open_kids[random.randrange(len(open_kids))]
            path.append(curr)
        self._path = path
        self._pos = -self._lead
        self._drop_hue = (self.hue + self._drop_idx * self._drop_hue_step) % 256.0
        self._drop_idx += 1

    def reset(self):
        self.hue = float(random.randrange(256))
        self._settled = [None] * self._count
        self._drop_idx = 0
        self._phase = "FALL"
        self._phase_t = 0.0
        self._spawn_drop()

    def next_color(self):
        shift = 67.0
        self.hue = (self.hue + shift) % 256.0
        self._drop_hue = (self._drop_hue + shift) % 256.0
        for i in range(self._count):
            if self._settled[i] is not None:
                self._settled[i] = (self._settled[i] + shift) % 256.0

    def update(self, dt):
        if self._phase == "HOLD":
            self._phase_t += dt
            if self._phase_t >= self._hold_full_s:
                self._phase = "DRAIN"
                self._phase_t = 0.0
            return [to_rgb(colorwheel(h)) if h is not None else (0, 0, 0) for h in self._settled]

        if self._phase == "DRAIN":
            self._phase_t += dt
            if self._phase_t >= self._drain_s:
                self._settled = [None] * self._count
                self._phase = "PAUSE"
                self._phase_t = 0.0
                return [(0, 0, 0)] * self._count
            frame = [(0, 0, 0)] * self._count
            prog = self._phase_t / self._drain_s
            for i, h in enumerate(self._settled):
                if h is None:
                    continue
                # Bottom row (row 3) fades first, top row (row 0) fades last
                row_delay = (3 - self._rows[i]) * 0.16
                local = max(0.0, min(1.0, (prog - row_delay) / 0.52))
                s = 1.0 - local
                frame[i] = scale_color(colorwheel(h), s * s)
            return frame

        if self._phase == "PAUSE":
            self._phase_t += dt
            if self._phase_t >= self._pause_s:
                self.hue = (self.hue + 67.0) % 256.0
                self._drop_idx = 0
                self._phase = "FALL"
                self._spawn_drop()
            return [(0, 0, 0)] * self._count

        # self._phase == "FALL"
        self._pos += self._fall_speed * dt
        last = len(self._path) - 1
        end_pos = (last + self._trail) if last > 0 else 0.0
        if self._pos >= end_pos:
            self._settled[self._path[last]] = self._drop_hue
            if self._settled[0] is not None:
                self._phase = "HOLD"
                self._phase_t = 0.0
            else:
                self._spawn_drop()
                last = len(self._path) - 1

        frame = [to_rgb(colorwheel(h)) if h is not None else (0, 0, 0) for h in self._settled]
        if self._phase == "FALL":
            drop_rgb = to_rgb(colorwheel(self._drop_hue))
            for k, node_i in enumerate(self._path):
                if k == last and self._pos >= last:
                    frame[node_i] = drop_rgb
                    continue
                lag = self._pos - k
                if 0.0 <= lag < self._trail:
                    t = 1.0 - (lag / self._trail)
                    frame[node_i] = scale_color(drop_rgb, t * t)
                elif -self._lead < lag < 0.0:
                    t = 1.0 + (lag / self._lead)
                    frame[node_i] = scale_color(drop_rgb, t * t)
        return frame


class ModeTransition:
    """Three-phase mode transition: HOLD -> WAVE wipe to dark -> FADE_IN."""

    def __init__(
        self,
        nodes,
        from_colors,
        to_colors,
        *,
        wave_color=0xFFFFFF,
        direction=math.pi / 2.0,
        hold_s=0.1,
        wave_speed_mm_s=130.0,
        wave_half_width_mm=24.0,
        fade_in_s=0.5,
        wipe_previous=True,
    ):
        self._coords = centered_positions(nodes)
        self._count = len(self._coords)
        self._from_colors = [to_rgb(c) for c in from_colors]
        self._to_colors = [to_rgb(c) for c in to_colors]
        self._wave_rgb = to_rgb(wave_color)
        self._cos_d = math.cos(direction)
        self._sin_d = math.sin(direction)
        self._hold_s = float(hold_s)
        self._wave_speed = float(wave_speed_mm_s)
        self._half_width = float(wave_half_width_mm)
        self._fade_in_s = float(fade_in_s)
        self._wipe_previous = bool(wipe_previous)

        self._start_pos = -(TREE_RADIUS_MM + self._half_width)
        self._end_pos = TREE_RADIUS_MM + self._half_width
        self._wave_pos = self._start_pos
        self._elapsed = 0.0
        self._fade_elapsed = 0.0
        self._has_lit_target = any(c != (0, 0, 0) for c in self._to_colors)
        self.phase = "HOLD" if self._hold_s > 0.0 else "WAVE"

    @property
    def done(self):
        """True once the transition has finished fading into ``to_colors``."""
        return self.phase == "DONE"

    def _set_phase(self, new_phase):
        old = self.phase
        if new_phase != old:
            self.phase = new_phase
            log("TRANS", "phase {} -> {}".format(old, new_phase))

    def update(self, dt):
        """Advance by ``dt`` seconds and return a list of 10 (R, G, B) colors."""
        if self.phase == "DONE":
            return list(self._to_colors)

        if self.phase == "HOLD":
            self._elapsed += dt
            if self._elapsed < self._hold_s:
                return list(self._from_colors)
            self._set_phase("WAVE")

        if self.phase == "WAVE":
            self._wave_pos += self._wave_speed * dt
            if self._wave_pos > self._end_pos:
                if self._has_lit_target and self._fade_in_s > 0.0:
                    self._set_phase("FADE_IN")
                    self._fade_elapsed = 0.0
                    return [(0, 0, 0)] * self._count
                self._set_phase("DONE")
                return list(self._to_colors)

            frame = [(0, 0, 0)] * self._count
            for i in range(self._count):
                dx, dy = self._coords[i]
                proj = dx * self._cos_d + dy * self._sin_d
                dist = proj - self._wave_pos
                base = (
                    self._from_colors[i]
                    if (not self._wipe_previous or proj > self._wave_pos)
                    else (0, 0, 0)
                )
                if abs(dist) < self._half_width:
                    t = 0.5 * (1.0 + math.cos(math.pi * dist / self._half_width))
                    frame[i] = blend_color(base, self._wave_rgb, t * t)
                else:
                    frame[i] = base
            return frame

        # self.phase == "FADE_IN"
        self._fade_elapsed += dt
        progress = min(1.0, self._fade_elapsed / self._fade_in_s)
        if progress >= 1.0:
            self._set_phase("DONE")
            return list(self._to_colors)

        factor = progress * progress
        return [scale_color(c, factor) for c in self._to_colors]
