"""Enumeration of TreePuzzle modes."""


class Mode:

    LVL_1 = "lvl_1"
    LVL_2 = "lvl_2"
    LVL_3 = "lvl_3"
    PULSE = "pulse"
    RAINBOW = "rainbow"
    CASCADE = "cascade"
    SPARKLE = "sparkle"
    TWINKLE = "twinkle"
    RING = "ring"
    SWEEP = "sweep"
    CYCLE = "cycle"
    FILL = "fill"
    RIPPLE = "ripple"
    WINDMILL = "windmill"
    GRAVITY = "gravity"

    ALL = (
        LVL_1,
        LVL_2,
        LVL_3,
        PULSE,
        RAINBOW,
        CASCADE,
        SPARKLE,
        TWINKLE,
        RING,
        SWEEP,
        CYCLE,
        FILL,
        RIPPLE,
        WINDMILL,
        GRAVITY,
    )
    GAME_MODES = (LVL_1, LVL_2, LVL_3)
    ANIMATION_MODES = (
        PULSE,
        RAINBOW,
        RIPPLE,
        CASCADE,
        FILL,
        GRAVITY,
        SPARKLE,
        TWINKLE,
        RING,
        SWEEP,
        WINDMILL,
    )

    @classmethod
    def is_valid(cls, mode):
        return mode in cls.ALL

    @classmethod
    def to_index(cls, mode):
        return cls.ALL.index(mode) if mode in cls.ALL else 0

    @classmethod
    def from_index(cls, index):
        return cls.ALL[index] if 0 <= index < len(cls.ALL) else cls.LVL_1

    @classmethod
    def next(cls, mode):
        return cls.ALL[(cls.ALL.index(mode) + 1) % len(cls.ALL)]
