"""TreePuzzle CircuitPython entry point and error handler"""

import time
import traceback

import microcontroller

from controller import TreeController
from logger import log
import store
import telemetry
from treeboard import NUM_NODES, TreeBoard

DEFAULT_BRIGHTNESS = 0.12


def handle_fatal_exception(exc, tree=None, *, blink_s=0.25):
    # Log an unhandled error, blink top LED (node 0) red 3x, then reboot
    err_summary = "{}: {}".format(type(exc).__name__, exc)
    log("ERROR", "FATAL " + err_summary)
    traceback.print_exception(exc)
    telemetry.emit_error(err_summary)

    owned_tree = False
    if tree is None:
        tree = TreeBoard(brightness=DEFAULT_BRIGHTNESS, auto_write=False)
        owned_tree = True

    dark = [(0, 0, 0)] * NUM_NODES
    top_red = [(255, 0, 0)] + [(0, 0, 0)] * (NUM_NODES - 1)
    tree.leds.set_frame(dark)
    time.sleep(blink_s)
    for _ in range(3):
        tree.leds.set_frame(top_red)
        time.sleep(blink_s)
        tree.leds.set_frame(dark)
        time.sleep(blink_s)
    if owned_tree:
        tree.deinit()

    log("ERROR", "Rebooting board after fatal exception...")
    time.sleep(0.2)
    microcontroller.reset()


if __name__ == "__main__":
    tree = None
    try:
        store.init(default_brightness=DEFAULT_BRIGHTNESS)
        tree = TreeBoard(brightness=store.get_brightness(), auto_write=False)
        TreeController(tree).run()
    except KeyboardInterrupt:
        raise
    except Exception as exc:
        handle_fatal_exception(exc, tree=tree)
