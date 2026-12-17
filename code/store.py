"""Compact 21-byte RP2040 NVM persistence and settings.toml config reader."""

import os
import struct

import microcontroller

from logger import log
from modes import Mode

DEFAULT_BOARD_ID = "UNASSIGNED"
BRIGHTNESS_MIN = 0.01
BRIGHTNESS_MAX = 1.0
DEFAULT_BRIGHTNESS = 0.13
DEFAULT_BRIGHTNESS = 0.12

# 21-byte NVM layout: 
# magic(4s)
# mode_idx(B)
# brightness*1000(I),
# wins_lvl_1(I), wins_lvl_2(I), wins_lvl_3(I)
# total_moves(I)
# boot_count(I)
_NVM_MAGIC = b"TREE"
_NVM_FMT = "<4sBIIIIII"
_NVM_SIZE = struct.calcsize(_NVM_FMT)

_BOARD_ID = DEFAULT_BOARD_ID

_STATE = {
    "brightness": DEFAULT_BRIGHTNESS,
    "last_mode": Mode.LVL_1,
    "wins": {Mode.LVL_1: 0, Mode.LVL_2: 0, Mode.LVL_3: 0},
    "total_moves": 0,
    "boot_count": 0,
}


def _parse_brightness(val, default):
    if val is None:
        return default
    try:
        f = float(val)
    except ValueError:
        return default
    if f > 1.0:
        f /= 100.0
    return max(BRIGHTNESS_MIN, min(BRIGHTNESS_MAX, f))

def convert_int(value):
    return min(0xFFFFFFFF, max(0, int(value)))

def _load_nvm():
    magic, mode_i, bri_m, w1, w2, w3, moves, boots = struct.unpack(
        _NVM_FMT, bytes(microcontroller.nvm[:_NVM_SIZE])
    )
    if magic != _NVM_MAGIC:
        log("NVM","Loading NVM failed, using defaults")
        return False
    _STATE["brightness"] = (bri_m / 1000.0)
    _STATE["last_mode"] = Mode.from_index(mode_i)
    _STATE["wins"] = {Mode.LVL_1: w1, Mode.LVL_2: w2, Mode.LVL_3: w3}
    _STATE["total_moves"] = moves
    _STATE["boot_count"] = boots
    return True


def save():
    """Pack and write state into RP2040 NVM (skips flash write if unchanged)."""
    w = _STATE["wins"]
    raw = struct.pack(
        _NVM_FMT,
        _NVM_MAGIC,
        Mode.to_index(_STATE["last_mode"]),
        int(round(_STATE["brightness"] * 1000.0)),
        convert_int(w[Mode.LVL_1]),
        convert_int(w[Mode.LVL_2]),
        convert_int(w[Mode.LVL_3]),
        convert_int(_STATE["total_moves"]),
        convert_int(_STATE["boot_count"]),
    )
    if bytes(microcontroller.nvm[:_NVM_SIZE]) != raw:
        microcontroller.nvm[:_NVM_SIZE] = raw


def init(default_brightness=DEFAULT_BRIGHTNESS):
    """Load BOARD_ID & DEFAULT_BRIGHTNESS from settings.toml and restore NVM."""
    global _BOARD_ID
    _BOARD_ID = str(os.getenv("BOARD_ID") or DEFAULT_BOARD_ID)
    cfg_brightness = _parse_brightness(os.getenv("DEFAULT_BRIGHTNESS"), default_brightness)

    if not _load_nvm():
        _STATE["brightness"] = cfg_brightness
        _STATE["last_mode"] = Mode.LVL_1
        _STATE["wins"] = {Mode.LVL_1: 0, Mode.LVL_2: 0, Mode.LVL_3: 0}
        _STATE["total_moves"] = 0
        _STATE["boot_count"] = 0

    _STATE["boot_count"] += 1
    save()
    w = _STATE["wins"]
    log(
        "STATS",
        "loaded id={} bri={:.3f} wins=L1:{}/L2:{}/L3:{} moves={} boots={}".format(
            _BOARD_ID, _STATE["brightness"],
            w[Mode.LVL_1], w[Mode.LVL_2], w[Mode.LVL_3],
            _STATE["total_moves"], _STATE["boot_count"],
        ),
    )


def get_board_id():
    return _BOARD_ID

def get_brightness():
    return _STATE["brightness"]


def set_brightness(value):
    clamped = round(value, 3)
    _STATE["brightness"] = clamped

    # don't save brightness changes, they are to often
    # hope they get saved with mode change etc
    # save()


def set_last_mode(mode):
    if Mode.is_valid(mode) and _STATE["last_mode"] != mode:
        _STATE["last_mode"] = mode
        save()


def get_stats():
    return {
        "brightness": round(_STATE["brightness"], 3),
        "last_mode": _STATE["last_mode"],
        "wins": dict(_STATE["wins"]),
        "total_moves": int(_STATE["total_moves"]),
        "boot_count": int(_STATE["boot_count"]),
    }


def record_win(mode, moves=0):
    if mode in _STATE["wins"]:
        _STATE["wins"][mode] += 1
    _STATE["total_moves"] += max(0, int(moves))
    save()
    w = _STATE["wins"]
    log(
        "STATS",
        "win mode={} moves={} wins=L1:{}/L2:{}/L3:{} total_moves={}".format(
            mode, int(moves), w[Mode.LVL_1], w[Mode.LVL_2], w[Mode.LVL_3], _STATE["total_moves"]
        ),
    )


def reset_stats():
    _STATE["wins"] = {Mode.LVL_1: 0, Mode.LVL_2: 0, Mode.LVL_3: 0}
    _STATE["total_moves"] = 0
    save()
    log("STATS", "win stats reset")
