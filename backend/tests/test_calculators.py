import pytest
from pydantic import ValidationError

from app.schemas.calculators import CarrelageParams, PeintureParams
from app.services.calculators import carrelage, peinture


def _line(lines, name):
    return next(line for line in lines if line.template_name == name)


class TestPeintureCalculator:
    def test_basic_room(self):
        params = PeintureParams(
            length_m=5, width_m=4, height_m=2.5, num_doors=1, num_windows=1, num_coats=2
        )
        lines = peinture.calculate(params)

        # 2*(5+4)*2.5 - (1*1.6 + 1*1.5) = 45 - 3.1 = 41.9 walls + 20 ceiling = 61.9 m²
        paint = _line(lines, "Peinture")
        assert "61.9" in paint.notes
        # 61.9 / 10 * 2 = 12.38L -> packed as 10 + 2.5 = 12.5L
        assert paint.quantity == 12.5
        assert paint.unit == "L"

        primer = _line(lines, "Sous-couche")
        # 61.9 / 12 = 5.16L -> packed as 5 + 2.5 = 7.5L
        assert primer.quantity == 7.5

    def test_no_ceiling(self):
        with_ceiling = peinture.calculate(
            PeintureParams(length_m=4, width_m=4, height_m=2.5, num_doors=0, num_windows=0)
        )
        without_ceiling = peinture.calculate(
            PeintureParams(
                length_m=4, width_m=4, height_m=2.5, num_doors=0, num_windows=0, paint_ceiling=False
            )
        )
        assert (
            _line(without_ceiling, "Peinture").quantity < _line(with_ceiling, "Peinture").quantity
        )

    def test_openings_cannot_make_wall_surface_negative(self):
        # A tiny room with many doors/windows shouldn't underflow below zero.
        params = PeintureParams(
            length_m=1, width_m=1, height_m=2, num_doors=5, num_windows=5, paint_ceiling=False
        )
        lines = peinture.calculate(params)
        assert _line(lines, "Peinture").quantity >= 0

    def test_minimum_one_roller_and_drop_cloth(self):
        params = PeintureParams(length_m=1, width_m=1, height_m=2, num_doors=0, num_windows=0)
        lines = peinture.calculate(params)
        assert _line(lines, "Rouleau").quantity >= 1
        assert _line(lines, "Bâche de protection").quantity >= 1

    def test_rejects_invalid_params(self):
        with pytest.raises(ValidationError):
            PeintureParams(length_m=-1, width_m=4, height_m=2.5)


class TestCarrelageCalculator:
    def test_basic_bathroom(self):
        params = CarrelageParams(
            floor_surface_m2=6,
            wall_surface_m2=10,
            tile_format="30x60",
            laying_type="straight",
            needs_leveling=True,
        )
        lines = carrelage.calculate(params)

        # (6+10) * 1.10 = 17.6 m² / 1.44 m² per box = 12.2 -> 13 boxes
        assert _line(lines, "Carrelage").quantity == 13
        # 16 * 5 / 25 = 3.2 -> 4 bags
        assert _line(lines, "Colle à carrelage").quantity == 4
        # 16 * 0.5 / 5 = 1.6 -> 2 bags
        assert _line(lines, "Joint de carrelage").quantity == 2
        assert _line(lines, "Natte d'étanchéité").quantity == 2
        assert _line(lines, "Ragréage").quantity == 2

    def test_diagonal_laying_uses_more_material_than_straight(self):
        straight = carrelage.calculate(
            CarrelageParams(floor_surface_m2=10, laying_type="straight")
        )
        diagonal = carrelage.calculate(
            CarrelageParams(floor_surface_m2=10, laying_type="diagonal")
        )
        assert _line(diagonal, "Carrelage").quantity >= _line(straight, "Carrelage").quantity

    def test_no_wall_surface_skips_membrane(self):
        lines = carrelage.calculate(CarrelageParams(floor_surface_m2=10, wall_surface_m2=0))
        assert all(line.template_name != "Natte d'étanchéité" for line in lines)

    def test_no_leveling_skips_leveling_compound(self):
        lines = carrelage.calculate(
            CarrelageParams(floor_surface_m2=10, needs_leveling=False)
        )
        assert all(line.template_name != "Ragréage" for line in lines)

    def test_rejects_invalid_tile_format(self):
        with pytest.raises(ValidationError):
            CarrelageParams(floor_surface_m2=10, tile_format="90x90")
