"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiError, apiFetch } from "@/lib/api";
import type { Project } from "@/types/project";

const TILE_FORMATS = ["20x20", "30x30", "30x60", "60x60"] as const;
const LAYING_TYPES = [
  { value: "straight", label: "Droite" },
  { value: "diagonal", label: "Diagonale" },
] as const;

const schema = z.object({
  name: z.string().min(1, "Le nom est requis"),
  location_postal_code: z.string().optional(),
  floor_surface_m2: z.coerce.number().positive("Doit être positif").max(500),
  wall_surface_m2: z.coerce.number().min(0).max(500),
  tile_format: z.enum(TILE_FORMATS),
  laying_type: z.enum(["straight", "diagonal"]),
  needs_leveling: z.boolean(),
});

type Values = z.infer<typeof schema>;

export function CarrelageForm({ token }: { token: string }) {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      wall_surface_m2: 0,
      tile_format: "30x60",
      laying_type: "straight",
      needs_leveling: false,
    },
  });

  async function onSubmit(values: Values) {
    setServerError(null);
    const { name, location_postal_code, ...params } = values;
    try {
      const project = await apiFetch<Project>("/projects", {
        method: "POST",
        token,
        body: JSON.stringify({
          type: "carrelage",
          name,
          location_postal_code,
          params,
        }),
      });
      router.push(`/projects/${project.id}`);
      router.refresh();
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : "Une erreur est survenue.");
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4">
      <div className="flex flex-col gap-2">
        <Label htmlFor="name">Nom du projet</Label>
        <Input id="name" placeholder="Ex. Salle de bain" {...register("name")} />
        {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="location_postal_code">Code postal (optionnel)</Label>
        <Input id="location_postal_code" placeholder="1000" {...register("location_postal_code")} />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-2">
          <Label htmlFor="floor_surface_m2">Surface sol (m²)</Label>
          <Input id="floor_surface_m2" type="number" step="0.1" {...register("floor_surface_m2")} />
          {errors.floor_surface_m2 && (
            <p className="text-sm text-destructive">{errors.floor_surface_m2.message}</p>
          )}
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="wall_surface_m2">Surface murs (m², optionnel)</Label>
          <Input id="wall_surface_m2" type="number" step="0.1" {...register("wall_surface_m2")} />
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-2">
          <Label htmlFor="tile_format">Format du carrelage</Label>
          <select
            id="tile_format"
            {...register("tile_format")}
            className="h-9 rounded-md border border-input bg-transparent px-3 text-sm shadow-xs"
          >
            {TILE_FORMATS.map((format) => (
              <option key={format} value={format}>
                {format} cm
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="laying_type">Type de pose</Label>
          <select
            id="laying_type"
            {...register("laying_type")}
            className="h-9 rounded-md border border-input bg-transparent px-3 text-sm shadow-xs"
          >
            {LAYING_TYPES.map((type) => (
              <option key={type.value} value={type.value}>
                {type.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" {...register("needs_leveling")} className="size-4" />
        Ragréage du sol nécessaire
      </label>

      {serverError && <p className="text-sm text-destructive">{serverError}</p>}

      <Button type="submit" disabled={isSubmitting} className="w-fit">
        {isSubmitting ? "Création..." : "Créer le projet"}
      </Button>
    </form>
  );
}
