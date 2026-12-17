"""Aligned USB-serial telemetry and [CMD] command reader for TreePuzzle_V1

Output format:
    [TELEM] [   0.015s] [BOOT     ] id=TREE-001 ver=1.4.0 uid=...
    [RESP]  [  16.000s] [PONG     ] id=TREE-001 ver=1.4.0

Incoming serial commands must start with ``[CMD] ``:
    [CMD] ping
    [CMD] get info
    [CMD] get stats
    [CMD] get state
    [CMD] reset stats
    [CMD] set mode <lvl_1|lvl_2|lvl_3|pulse|rainbow|ripple|cascade|fill|gravity|sparkle|twinkle|ring|sweep|windmill|cycle>
    [CMD] set brightness <0.01..1.0>
    [CMD] set game <10 digits or comma-separated states>
    [CMD] set leds <r,g,b>
    [CMD] set led <0..9> <r,g,b>
    [CMD] reboot
"""

import sys
import time

import microcontroller
import supervisor

import store

SW_VERSION = "2.2.0"
TELEM_PREFIX = "[TELEM]"
RESP_PREFIX = "[RESP]"
CMD_PREFIX = "[CMD]"
HEARTBEAT_INTERVAL_S = 10.0
ENABLED = True

_START_TIME = time.monotonic()
_HW_UID = "".join("{:02X}".format(b) for b in microcontroller.cpu.uid)
_LAST_HEARTBEAT = _START_TIME
_LAST_TICK = None
_AVG_DT = 0.0
_AVG_WORK = 0.0
_RX_BUFFER = ""


def init():
    """Reset telemetry clock, heartbeat timer, and command buffer."""
    global _START_TIME, _LAST_HEARTBEAT, _LAST_TICK, _AVG_DT, _AVG_WORK, _RX_BUFFER
    _START_TIME = time.monotonic()
    _LAST_HEARTBEAT = _START_TIME
    _LAST_TICK = None
    _AVG_DT = 0.0
    _AVG_WORK = 0.0
    _RX_BUFFER = ""


def _wins_text(wins):
    return "{}/{}/{}".format(wins["lvl_1"], wins["lvl_2"], wins["lvl_3"])


def _info_text(mode=None):
    stats = store.get_stats()
    return "id={} ver={} uid={} mode={} bri={:.3f}".format(
        store.get_board_id(),
        SW_VERSION,
        _HW_UID,
        mode or stats["last_mode"],
        stats["brightness"],
    )


def _stats_text():
    stats = store.get_stats()
    hz = (1.0 / _AVG_DT) if _AVG_DT > 0.0 else 0.0
    return "id={} ver={} wins={} moves={} boots={} last_mode={} tick_ms={:.1f} work_ms={:.1f} hz={:.1f}".format(
        store.get_board_id(),
        SW_VERSION,
        _wins_text(stats["wins"]),
        stats["total_moves"],
        stats["boot_count"],
        stats["last_mode"],
        _AVG_DT * 1000.0,
        _AVG_WORK * 1000.0,
        hz,
    )


def _state_text(leds=None):
    if not leds:
        return "[]"
    return "[" + ", ".join("({},{},{})".format(int(c[0]), int(c[1]), int(c[2])) for c in leds) + "]"


def format_line(event_type, text, prefix=TELEM_PREFIX):
    # Format: `[TELEM]/[RESP] [  time] [TYPE     ] text`
    elapsed = time.monotonic() - _START_TIME
    return "{:<7} [{:8.3f}s] [{:<9}] {}".format(prefix, elapsed, event_type.upper(), text)


def emit(event_type, text, force=False):
    if not ENABLED:
        return
    if not force and not supervisor.runtime.serial_connected:
        return
    print(format_line(event_type, text, prefix=TELEM_PREFIX))


def respond(resp_type, text):
    if not ENABLED:
        return
    print(format_line(resp_type, text, prefix=RESP_PREFIX))


def emit_boot(mode=None):
    stats = store.get_stats()
    text = "{} wins={} moves={} boots={}".format(
        _info_text(mode), _wins_text(stats["wins"]), stats["total_moves"], stats["boot_count"]
    )
    emit("BOOT", text, force=True)


def emit_heartbeat(mode=None):
    stats = store.get_stats()
    text = "{} wins={} moves={} boots={}".format(
        _info_text(mode), _wins_text(stats["wins"]), stats["total_moves"], stats["boot_count"]
    )
    emit("HEARTBEAT", text)


def emit_win(mode, moves=0):
    stats = store.get_stats()
    text = "id={} ver={} mode={} moves={} wins={} total_moves={}".format(
        store.get_board_id(), SW_VERSION, mode, int(moves), _wins_text(stats["wins"]), stats["total_moves"]
    )
    emit("WIN", text)


def emit_fail(mode, moves=0, maxmoves=0):
    text = "id={} ver={} mode={} moves={} maxmoves={}".format(
        store.get_board_id(), SW_VERSION, mode, int(moves), int(maxmoves)
    )
    emit("FAIL", text)


def emit_error(error_msg):
    emit("ERROR", "id={} ver={} err={}".format(store.get_board_id(), SW_VERSION, error_msg), force=True)


def _dispatch_command(cmd_line, mode=None, leds=None, on_command=None):
    parts = cmd_line.strip().split()
    if not parts:
        return
    head = parts[0].lower()
    sub = parts[1].lower() if len(parts) > 1 else ""

    if head == "ping":
        respond("PONG", "id={} ver={}".format(store.get_board_id(), SW_VERSION))

    elif head == "get":
        if sub == "info":
            respond("INFO", _info_text(mode))
        elif sub == "stats":
            respond("STATS", _stats_text())
        elif sub == "state":
            respond("LEDS", _state_text(leds))
        else:
            respond("ERR", "unknown command: {}".format(cmd_line.strip()))

    elif head == "reset":
        if sub == "stats":
            store.reset_stats()
            respond("STATS", _stats_text())
        else: 
            respond("ERR", "unknown command: {}".format(cmd_line.strip()))

    elif on_command is not None:
        err = on_command(parts)
        if err:
            respond("ERR", err)
        else:
            respond("OK", cmd_line.strip())

    else:
        respond("ERR", "unknown command: {}".format(cmd_line.strip()))


def _poll_serial_commands(mode=None, leds=None, on_command=None):
    global _RX_BUFFER
    max_chars = 64
    while max_chars > 0 and supervisor.runtime.serial_bytes_available:
        max_chars -= 1
        ch = sys.stdin.read(1)
        if not ch:
            break
        if ch in ("\r", "\n"):
            line = _RX_BUFFER.strip()
            _RX_BUFFER = ""
            if line[:len(CMD_PREFIX)].upper() == CMD_PREFIX:
                _dispatch_command(line[len(CMD_PREFIX):], mode=mode, leds=leds, on_command=on_command)
        elif len(_RX_BUFFER) < 96:
            _RX_BUFFER += ch


def record_work(work_s):
    """Update exponential moving average of per-tick CPU work time."""
    global _AVG_WORK
    if work_s >= 0.0:
        _AVG_WORK = work_s if _AVG_WORK == 0.0 else (_AVG_WORK + (work_s - _AVG_WORK) * 0.05)


def tick(now, mode=None, leds=None, on_command=None):
    global _LAST_HEARTBEAT, _LAST_TICK, _AVG_DT
    if _LAST_TICK is not None:
        dt = now - _LAST_TICK
        if dt > 0.0:
            _AVG_DT = dt if _AVG_DT == 0.0 else (_AVG_DT + (dt - _AVG_DT) * 0.05)
    _LAST_TICK = now

    if not ENABLED:
        return
    _poll_serial_commands(mode=mode, leds=leds, on_command=on_command)
    if supervisor.runtime.serial_connected and (now - _LAST_HEARTBEAT) >= HEARTBEAT_INTERVAL_S:
        _LAST_HEARTBEAT = now
        emit_heartbeat(mode=mode)
