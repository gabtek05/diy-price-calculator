from typing import Literal

from pydantic import BaseModel, Field

TileFormat = Literal["20x20", "30x30", "30x60", "60x60"]
LayingType = Literal["straight", "diagonal"]


class PeintureParams(BaseModel):
    length_m: float = Field(gt=0, le=50)
    width_m: float = Field(gt=0, le=50)
    height_m: float = Field(gt=0, le=6, default=2.5)
    num_doors: int = Field(ge=0, le=20, default=1)
    num_windows: int = Field(ge=0, le=20, default=1)
    num_coats: int = Field(ge=1, le=5, default=2)
    paint_ceiling: bool = True


class CarrelageParams(BaseModel):
    floor_surface_m2: float = Field(gt=0, le=500)
    wall_surface_m2: float = Field(ge=0, le=500, default=0)
    tile_format: TileFormat = "30x60"
    laying_type: LayingType = "straight"
    needs_leveling: bool = False
