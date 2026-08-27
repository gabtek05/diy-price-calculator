import { z } from "zod";

export const peintureProjectSchema = z.object({
  name: z.string().min(1, "Le nom est requis"),
  location_postal_code: z.string().optional(),
  length_m: z.coerce.number().positive("Doit être positif").max(50),
  width_m: z.coerce.number().positive("Doit être positif").max(50),
  height_m: z.coerce.number().positive("Doit être positif").max(6),
  num_doors: z.coerce.number().int().min(0).max(20),
  num_windows: z.coerce.number().int().min(0).max(20),
  num_coats: z.coerce.number().int().min(1).max(5),
  paint_ceiling: z.boolean(),
});

export type PeintureProjectValues = z.infer<typeof peintureProjectSchema>;

export const TILE_FORMATS = ["20x20", "30x30", "30x60", "60x60"] as const;

export const carrelageProjectSchema = z.object({
  name: z.string().min(1, "Le nom est requis"),
  location_postal_code: z.string().optional(),
  floor_surface_m2: z.coerce.number().positive("Doit être positif").max(500),
  wall_surface_m2: z.coerce.number().min(0).max(500),
  tile_format: z.enum(TILE_FORMATS),
  laying_type: z.enum(["straight", "diagonal"]),
  needs_leveling: z.boolean(),
});

export type CarrelageProjectValues = z.infer<typeof carrelageProjectSchema>;
