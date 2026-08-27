import { describe, expect, it } from "vitest";

import { carrelageProjectSchema, peintureProjectSchema } from "./validation";

describe("peintureProjectSchema", () => {
  const valid = {
    name: "Salon",
    location_postal_code: "1000",
    length_m: 5,
    width_m: 4,
    height_m: 2.5,
    num_doors: 1,
    num_windows: 1,
    num_coats: 2,
    paint_ceiling: true,
  };

  it("accepts a valid payload", () => {
    expect(peintureProjectSchema.safeParse(valid).success).toBe(true);
  });

  it("rejects a missing name", () => {
    const result = peintureProjectSchema.safeParse({ ...valid, name: "" });
    expect(result.success).toBe(false);
  });

  it("rejects a non-positive length", () => {
    const result = peintureProjectSchema.safeParse({ ...valid, length_m: 0 });
    expect(result.success).toBe(false);
  });

  it("rejects a length over the 50m cap", () => {
    const result = peintureProjectSchema.safeParse({ ...valid, length_m: 51 });
    expect(result.success).toBe(false);
  });

  it("coerces numeric strings from form inputs", () => {
    const result = peintureProjectSchema.safeParse({ ...valid, length_m: "5" });
    expect(result.success).toBe(true);
    if (result.success) {
      expect(result.data.length_m).toBe(5);
    }
  });

  it("rejects zero coats", () => {
    const result = peintureProjectSchema.safeParse({ ...valid, num_coats: 0 });
    expect(result.success).toBe(false);
  });
});

describe("carrelageProjectSchema", () => {
  const valid = {
    name: "Salle de bain",
    floor_surface_m2: 6,
    wall_surface_m2: 10,
    tile_format: "30x60",
    laying_type: "straight",
    needs_leveling: true,
  };

  it("accepts a valid payload", () => {
    expect(carrelageProjectSchema.safeParse(valid).success).toBe(true);
  });

  it("accepts zero wall surface (floor-only project)", () => {
    const result = carrelageProjectSchema.safeParse({ ...valid, wall_surface_m2: 0 });
    expect(result.success).toBe(true);
  });

  it("rejects a negative wall surface", () => {
    const result = carrelageProjectSchema.safeParse({ ...valid, wall_surface_m2: -1 });
    expect(result.success).toBe(false);
  });

  it("rejects an unknown tile format", () => {
    const result = carrelageProjectSchema.safeParse({ ...valid, tile_format: "90x90" });
    expect(result.success).toBe(false);
  });

  it("rejects an unknown laying type", () => {
    const result = carrelageProjectSchema.safeParse({ ...valid, laying_type: "curved" });
    expect(result.success).toBe(false);
  });
});
