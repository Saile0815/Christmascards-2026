"""Hardware abstraction for the TreePuzzle_V1 RP2040 Christmas-tree PCB.

Tree layout (logical node indices 0..9, top-to-bottom, left-to-right):

             [0: D1 / SW1]
          [1: D2]     [2: D3]
       [3: D6]  [4: D5]  [5: D4]
    [6: D7] [7: D8] [8: D9] [9: D10]

Electrical mapping:
    - Buttons SW1..SW10 are active-low to GND on GP0..GP9 (internal pull-ups enabled).
    - WS2812B LEDs D1..D10 are driven via GP16 in daisy-chain order:
      D7(0) -> D6(1) -> D2(2) -> D1(3) -> D3(4) -> D5(5) -> D8(6) -> D9(7) -> D4(8) -> D10(9).
"""

from collections import namedtuple

import adafruit_pixelbuf
import board
import digitalio
import keypad
import neopixel_write

from logger import log

NUM_NODES = 10
LED_PIN = board.GP16

EDGES = (
    (0, 1), (0, 2),
    (1, 2),
    (1, 3), (1, 4), (2, 4), (2, 5),
    (3, 4), (4, 5),
    (3, 6), (3, 7), (4, 7), (4, 8), (5, 8), (5, 9),
    (6, 7), (7, 8), (8, 9),
)

def _build_neighbors(num_nodes, edges):
    adjacent_nodes = [[] for _ in range(num_nodes)]
    for start_node, end_node in edges:
        adjacent_nodes[start_node].append(end_node)
        adjacent_nodes[end_node].append(start_node)
    return tuple(tuple(sorted(nbs)) for nbs in adjacent_nodes)

NEIGHBORS = _build_neighbors(NUM_NODES, EDGES)

NodeSpec = namedtuple(
    "NodeSpec",
    ("index", "row", "col", "led_ref", "button_ref", "pin", "chain_index", "pos_mm", "pos", "neighbors"),
)

NODES = (
    NodeSpec(0, 0, 0, "D1",  "SW1",  board.GP4, 3, (0.0, 79.5),    (0.0, 1.0),     NEIGHBORS[0]),
    NodeSpec(1, 1, 0, "D2",  "SW2",  board.GP6, 2, (-9.5, 53.0),   (-0.325, 0.667), NEIGHBORS[1]),
    NodeSpec(2, 1, 1, "D3",  "SW3",  board.GP3, 4, (9.5, 53.0),    (0.325, 0.667),  NEIGHBORS[2]),
    NodeSpec(3, 2, 0, "D6",  "SW6",  board.GP7, 1, (-20.0, 26.5),  (-0.684, 0.333), NEIGHBORS[3]),
    NodeSpec(4, 2, 1, "D5",  "SW5",  board.GP5, 5, (0.0, 26.5),    (0.0, 0.333),    NEIGHBORS[4]),
    NodeSpec(5, 2, 2, "D4",  "SW4",  board.GP2, 8, (20.0, 26.5),   (0.684, 0.333),  NEIGHBORS[5]),
    NodeSpec(6, 3, 0, "D7",  "SW7",  board.GP9, 0, (-29.25, 0.0),  (-1.0, 0.0),     NEIGHBORS[6]),
    NodeSpec(7, 3, 1, "D8",  "SW8",  board.GP8, 6, (-9.75, 0.0),   (-0.333, 0.0),   NEIGHBORS[7]),
    NodeSpec(8, 3, 2, "D9",  "SW9",  board.GP1, 7, (9.75, 0.0),    (0.333, 0.0),    NEIGHBORS[8]),
    NodeSpec(9, 3, 3, "D10", "SW10", board.GP0, 9, (29.25, 0.0),   (1.0, 0.0),      NEIGHBORS[9]),
)

BUTTON_PINS = tuple(n.pin for n in NODES)
LED_CHAIN_ORDER = tuple(n.chain_index for n in NODES)


class _WS2812B(adafruit_pixelbuf.PixelBuf):
    def __init__(self, pin, count, *, brightness=0.25, auto_write=True):
        self._pin = digitalio.DigitalInOut(pin)
        self._pin.direction = digitalio.Direction.OUTPUT
        super().__init__(count, byteorder="GRB", brightness=brightness, auto_write=auto_write)

    def _transmit(self, buffer):
        neopixel_write.neopixel_write(self._pin, buffer)

    def deinit(self):
        if self._pin is not None:
            self._pin.deinit()
            self._pin = None


class TreeLEDs:
    # Logical-index (0..9) of the 10 WS2812B LEDs

    def __init__(self, pin=LED_PIN, *, brightness=0.25, auto_write=True):
        self._strip = _WS2812B(pin, NUM_NODES, brightness=brightness, auto_write=auto_write)
        self._chain_order = LED_CHAIN_ORDER

    def __setitem__(self, key, value):
        if isinstance(key, slice):
            indices = range(*key.indices(NUM_NODES))
            was_auto = self._strip.auto_write
            self._strip.auto_write = False
            try:
                for i, color in zip(indices, value):
                    self._strip[self._chain_order[i]] = color
            finally:
                self._strip.auto_write = was_auto
            if was_auto:
                self._strip.show()
            return
        self._strip[self._chain_order[key]] = value

    @property
    def raw(self):
        return self._strip

    @property
    def brightness(self):
        return self._strip.brightness

    @brightness.setter
    def brightness(self, value):
        old = self._strip.brightness
        self._strip.brightness = value
        if self._strip.brightness != old:
            log("SETTING", "brightness: {:.2f} -> {:.2f}".format(old, self._strip.brightness))

    @property
    def auto_write(self):
        return self._strip.auto_write

    def set_frame(self, frame):
        """Write all 10 logical colors directly to the strip and push one update."""
        strip = self._strip
        order = self._chain_order
        for i in range(NUM_NODES):
            strip[order[i]] = frame[i]
        strip.show()

    def show(self):
        self._strip.show()

    def deinit(self):
        if self._strip is not None:
            try:
                self._strip.fill(0)
                if not self._strip.auto_write:
                    self._strip.show()
            finally:
                self._strip.deinit()
                self._strip = None


class TreeBoard:

    def __init__(self, *, brightness=0.25, auto_write=True, debounce_time=0.02):
        self.leds = TreeLEDs(LED_PIN, brightness=brightness, auto_write=auto_write)
        self.keys = keypad.Keys(BUTTON_PINS, value_when_pressed=False, pull=True, interval=debounce_time)
        self.nodes = NODES
        self.debounce_time = debounce_time
        self._deinited = False

    def node(self, index):
        return NODES[index]

    def neighbors(self, index, include_self=False):
        if include_self:
            return (index,) + NODES[index].neighbors
        return NODES[index].neighbors

    def poll_events(self):
        while True:
            event = self.keys.events.get()
            if event is None:
                break
            yield event

    def deinit(self):
        if self._deinited:
            return
        self._deinited = True
        self.leds.deinit()
        self.keys.deinit()
