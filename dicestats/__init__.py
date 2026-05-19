"""dicestats: seeded dice rolls with an ASCII histogram."""

from .dice import DiceError, DiceSpec, parse_spec, roll_many, roll_once

__all__ = ["DiceError", "DiceSpec", "parse_spec", "roll_many", "roll_once"]
__version__ = "0.1.0"
