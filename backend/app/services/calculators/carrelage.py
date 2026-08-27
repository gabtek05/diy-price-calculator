import math

from app.schemas.calculators import CarrelageParams
from app.services.calculators.base import MaterialLine

# m² of coverage per box, for common tile formats sold by Belgian DIY
# retailers — approximate, varies by brand/reference.
TILE_M2_PER_BOX = {
    "20x20": 1.0,
    "30x30": 1.08,
    "30x60": 1.44,
    "60x60": 1.44,
}

# Extra material to buy for cuts and breakage.
LOSS_PERCENT = {"straight": 0.10, "diagonal": 0.15}

ADHESIVE_KG_PER_M2 = 5.0
ADHESIVE_BAG_KG = 25.0

GROUT_KG_PER_M2 = 0.5
GROUT_BAG_KG = 5.0

WATERPROOF_MEMBRANE_ROLL_M2 = 15.0

# Self-leveling compound, for a typical 3mm layer.
LEVELING_KG_PER_M2 = 4.5
LEVELING_BAG_KG = 25.0


def calculate(params: CarrelageParams) -> list[MaterialLine]:
    total_surface = params.floor_surface_m2 + params.wall_surface_m2
    loss = LOSS_PERCENT[params.laying_type]
    surface_with_loss = total_surface * (1 + loss)

    m2_per_box = TILE_M2_PER_BOX[params.tile_format]
    num_boxes = math.ceil(surface_with_loss / m2_per_box)

    adhesive_bags = math.ceil(total_surface * ADHESIVE_KG_PER_M2 / ADHESIVE_BAG_KG)
    grout_bags = math.ceil(total_surface * GROUT_KG_PER_M2 / GROUT_BAG_KG)

    lines = [
        MaterialLine(
            "Carrelage",
            num_boxes,
            "boîte",
            f"{total_surface:.1f} m² + {loss * 100:.0f}% de perte = {surface_with_loss:.1f} m² "
            f"({m2_per_box:g} m²/boîte)",
        ),
        MaterialLine("Colle à carrelage", adhesive_bags, "sac (25kg)"),
        MaterialLine("Joint de carrelage", grout_bags, "sac (5kg)"),
    ]

    if params.wall_surface_m2 > 0:
        membrane_rolls = math.ceil(total_surface / WATERPROOF_MEMBRANE_ROLL_M2)
        lines.append(MaterialLine("Natte d'étanchéité", membrane_rolls, "rouleau"))

    if params.needs_leveling:
        leveling_bags = math.ceil(
            params.floor_surface_m2 * LEVELING_KG_PER_M2 / LEVELING_BAG_KG
        )
        lines.append(MaterialLine("Ragréage", leveling_bags, "sac (25kg)"))

    return lines
