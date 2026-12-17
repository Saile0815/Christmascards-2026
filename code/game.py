"""2-state Self + Adjacent puzzle logic for TreePuzzle_V1.

Toggles the pressed node and its neighbors (0 <-> 1); goal is all 10 LEDs ON.
When ``limit_moves=True`` (LVL 3), exceeding ``maxmoves`` fails the round.
"""

import random

from logger import log
from treeboard import NUM_NODES

COLOR_OFF = (0, 0, 0)
COLOR_ON = (255, 190, 30)


class TreeGame:

    def __init__(self, tree):
        self.tree = tree
        self.states = [0] * NUM_NODES
        self.moves = 0
        self.maxmoves = None

    def _apply_toggle(self, node_index):
        for idx in self.tree.neighbors(node_index, include_self=True):
            self.states[idx] ^= 1

    def reset(self, *, start_state=None, scramble_moves=None, limit_moves=False):
        if start_state is not None:
            if len(start_state) != NUM_NODES:
                raise ValueError("start_state must have length " + str(NUM_NODES))
            self.states = [1 if v else 0 for v in start_state]
            self.maxmoves = 10 if limit_moves else None
        elif scramble_moves is not None and scramble_moves > 0:
            n = min(int(scramble_moves), NUM_NODES)
            self.states = [1] * NUM_NODES
            pool = list(range(NUM_NODES))
            for _ in range(n):
                self._apply_toggle(pool.pop(random.randrange(len(pool))))
            self.maxmoves = n if limit_moves else None
        else:
            raise ValueError("Either start_state or scramble_moves has to be set")

        self.moves = 0
        log("GAME", "reset moves=0 maxmoves={} states={}".format(self.maxmoves, self.states))

    def press(self, node_index):
        """Toggle node + neighbors. Returns True (solved), False (out of moves), or None."""
        self._apply_toggle(node_index)
        self.moves += 1
        lit = sum(self.states)
        log("GAME", "press={} moves={}/{} goal={}/{} states={}".format(
            node_index, self.moves, self.maxmoves or "-", lit, NUM_NODES, self.states
        ))
        if lit == NUM_NODES:
            log("GAME", "SOLVED in {} moves".format(self.moves))
            return True
        if self.maxmoves is not None and self.moves >= self.maxmoves:
            log("GAME", "FAILED ({}/{} moves)".format(self.moves, self.maxmoves))
            return False
        return None

    def get_colors(self):
        return [COLOR_ON if s else COLOR_OFF for s in self.states]
