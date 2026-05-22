"""ASCII histogram rendering for dice totals."""

from __future__ import annotations

from collections import Counter
from typing import Iterable

from .dice import DiceSpec

DEFAULT_WIDTH = 40


def tally(totals: Iterable[int]) -> dict[int, int]:
    """Count how often each total appears, sorted by face value."""
    return dict(sorted(Counter(totals).items()))


def _bar(count: int, peak: int, width: int) -> str:
    if count <= 0 or peak <= 0:
        return ""
    length = max(1, round(count / peak * width))
    return "#" * length


def render(spec: DiceSpec, totals: Iterable[int], width: int = DEFAULT_WIDTH) -> str:
    """Build a monospace histogram plus a one line header."""
    values = list(totals)
    if not values:
        raise ValueError("need at least one roll to draw a histogram")
    counts = tally(values)
    peak = max(counts.values())
    mean = sum(values) / len(values)
    rows = [f"{spec.label()}  rolls={len(values)}  mean={mean:.2f}"]
    for face in range(spec.minimum, spec.maximum + 1):
        count = counts.get(face, 0)
        rows.append(f"{face:>4} {count:>5}  {_bar(count, peak, width)}")
    return "\n".join(rows)


def summary(spec: DiceSpec, totals: Iterable[int]) -> dict[str, object]:
    """Return the numbers behind the histogram, ready for json.dumps."""
    values = list(totals)
    if not values:
        raise ValueError("need at least one roll to summarise")
    return {
        "spec": spec.label(),
        "rolls": len(values),
        "mean": round(sum(values) / len(values), 3),
        "min": min(values),
        "max": max(values),
        "counts": tally(values),
    }
