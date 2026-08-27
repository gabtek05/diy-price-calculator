import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MaterialLine:
    """One computed shopping-list line, before it's matched to a MaterialTemplate row."""

    template_name: str
    quantity: float
    unit: str
    notes: str | None = None


def ceil_to_multiple(value: float, multiple: float) -> float:
    """Round `value` up to the nearest multiple, e.g. for whole-package quantities."""
    if multiple <= 0:
        raise ValueError("multiple must be positive")
    return math.ceil(value / multiple) * multiple
