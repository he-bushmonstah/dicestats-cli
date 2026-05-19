"""Parsing and rolling for simple NdS dice expressions."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

_SPEC_RE = re.compile(r"^(\d{1,3})d(\d{1,4})([+-]\d{1,3})?$", re.IGNORECASE)

MAX_DICE = 100
MAX_SIDES = 1000


class DiceError(ValueError):
    """Raised when a dice expression is malformed or out of bounds."""


@dataclass(frozen=True)
class DiceSpec:
    """A parsed NdS+M expression."""

    count: int
    sides: int
    modifier: int = 0

    @property
    def minimum(self) -> int:
        return self.count + self.modifier

    @property
    def maximum(self) -> int:
        return self.count * self.sides + self.modifier

    def label(self) -> str:
        if self.modifier:
            sign = "+" if self.modifier > 0 else "-"
            return f"{self.count}d{self.sides}{sign}{abs(self.modifier)}"
        return f"{self.count}d{self.sides}"


def parse_spec(text: str) -> DiceSpec:
    """Turn a string like ``3d6`` or ``2d8+1`` into a DiceSpec."""
    match = _SPEC_RE.match(text.strip())
    if match is None:
        raise DiceError(f"not a dice expression: {text!r}")
    count = int(match.group(1))
    sides = int(match.group(2))
    modifier = int(match.group(3) or 0)
    if count < 1 or count > MAX_DICE:
        raise DiceError(f"dice count must be 1..{MAX_DICE}, got {count}")
    if sides < 2 or sides > MAX_SIDES:
        raise DiceError(f"side count must be 2..{MAX_SIDES}, got {sides}")
    return DiceSpec(count=count, sides=sides, modifier=modifier)


def roll_once(spec: DiceSpec, rng: random.Random) -> int:
    """Roll the spec once and return the total."""
    total = sum(rng.randint(1, spec.sides) for _ in range(spec.count))
    return total + spec.modifier


def roll_many(spec: DiceSpec, rolls: int, seed: int | None = None) -> list[int]:
    """Return ``rolls`` totals from a generator seeded with ``seed``."""
    if rolls < 1:
        raise DiceError("rolls must be at least 1")
    rng = random.Random(seed)
    return [roll_once(spec, rng) for _ in range(rolls)]
