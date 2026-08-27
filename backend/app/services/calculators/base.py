from dataclasses import dataclass


@dataclass(frozen=True)
class MaterialLine:
    """One computed shopping-list line, before it's matched to a MaterialTemplate row."""

    template_name: str
    quantity: float
    unit: str
    notes: str | None = None
