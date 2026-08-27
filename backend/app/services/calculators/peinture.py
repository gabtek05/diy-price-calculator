import math

from app.schemas.calculators import PeintureParams
from app.services.calculators.base import MaterialLine

# Standard door/window openings deducted from wall surface, in m². Not asked
# on the form to keep the wizard short for the MVP — a fixed average per
# opening, consistent with how DIY retailers' own online calculators do it.
DOOR_AREA_M2 = 1.6
WINDOW_AREA_M2 = 1.5

# Coverage yields in m² per liter, typical for a mid-range acrylic paint on
# a primed wall / a primer on plaster or existing paint.
PAINT_YIELD_M2_PER_L = 10.0
PRIMER_YIELD_M2_PER_L = 12.0

PAINT_POT_SIZES_L = [10.0, 5.0, 2.5]
ROLLER_COVERAGE_M2 = 40.0
DROP_CLOTH_COVERAGE_M2 = 20.0


def _pots_needed(total_liters: float) -> tuple[float, str]:
    """Greedy-pack `total_liters` into the largest available pot sizes.

    Returns the purchasable total in liters (>= total_liters) and a
    human-readable breakdown for the shopping-list note.
    """
    remaining = total_liters
    breakdown: list[str] = []
    purchased_total = 0.0
    for size in PAINT_POT_SIZES_L:
        if remaining <= 0:
            break
        count = math.floor(remaining / size)
        # On the last (smallest) size, round the leftover up to one more pot
        # rather than leaving an unmet remainder.
        if size == PAINT_POT_SIZES_L[-1] and remaining - count * size > 0:
            count += 1
        if count > 0:
            breakdown.append(f"{count} x {size:g}L")
            purchased_total += count * size
            remaining -= count * size
    return purchased_total, ", ".join(breakdown)


def calculate(params: PeintureParams) -> list[MaterialLine]:
    surface_ouvertures = params.num_doors * DOOR_AREA_M2 + params.num_windows * WINDOW_AREA_M2
    surface_murs = max(
        0.0, 2 * (params.length_m + params.width_m) * params.height_m - surface_ouvertures
    )
    floor_area = params.length_m * params.width_m
    surface_plafond = floor_area if params.paint_ceiling else 0.0
    surface_totale = surface_murs + surface_plafond

    paint_needed_l = surface_totale / PAINT_YIELD_M2_PER_L * params.num_coats
    paint_purchase_l, paint_breakdown = _pots_needed(paint_needed_l)

    primer_needed_l = surface_totale / PRIMER_YIELD_M2_PER_L
    primer_purchase_l, primer_breakdown = _pots_needed(primer_needed_l)

    num_rollers = max(1, math.ceil(surface_totale / ROLLER_COVERAGE_M2))
    num_drop_cloths = max(1, math.ceil(floor_area / DROP_CLOTH_COVERAGE_M2))

    return [
        MaterialLine(
            "Peinture",
            paint_purchase_l,
            "L",
            f"Surface à peindre : {surface_totale:.1f} m² ({params.num_coats} couches) — "
            f"{paint_breakdown}",
        ),
        MaterialLine(
            "Sous-couche",
            primer_purchase_l,
            "L",
            f"1 couche sur {surface_totale:.1f} m² — {primer_breakdown}",
        ),
        MaterialLine("Rouleau", num_rollers, "pièce"),
        MaterialLine("Pinceau", 1, "pièce"),
        MaterialLine("Bâche de protection", num_drop_cloths, "pièce"),
    ]
