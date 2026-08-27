"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiError, apiFetch } from "@/lib/api";
import { peintureProjectSchema, type PeintureProjectValues as Values } from "@/lib/validation";
import type { Project } from "@/types/project";

export function PeintureForm({ token }: { token: string }) {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(peintureProjectSchema),
    defaultValues: {
      height_m: 2.5,
      num_doors: 1,
      num_windows: 1,
      num_coats: 2,
      paint_ceiling: true,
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
          type: "peinture",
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
        <Input id="name" placeholder="Ex. Salon" {...register("name")} />
        {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="location_postal_code">Code postal (optionnel)</Label>
        <Input id="location_postal_code" placeholder="1000" {...register("location_postal_code")} />
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="flex flex-col gap-2">
          <Label htmlFor="length_m">Longueur (m)</Label>
          <Input id="length_m" type="number" step="0.1" {...register("length_m")} />
          {errors.length_m && (
            <p className="text-sm text-destructive">{errors.length_m.message}</p>
          )}
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="width_m">Largeur (m)</Label>
          <Input id="width_m" type="number" step="0.1" {...register("width_m")} />
          {errors.width_m && <p className="text-sm text-destructive">{errors.width_m.message}</p>}
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="height_m">Hauteur (m)</Label>
          <Input id="height_m" type="number" step="0.1" {...register("height_m")} />
          {errors.height_m && (
            <p className="text-sm text-destructive">{errors.height_m.message}</p>
          )}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="flex flex-col gap-2">
          <Label htmlFor="num_doors">Nombre de portes</Label>
          <Input id="num_doors" type="number" {...register("num_doors")} />
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="num_windows">Nombre de fenêtres</Label>
          <Input id="num_windows" type="number" {...register("num_windows")} />
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="num_coats">Nombre de couches</Label>
          <Input id="num_coats" type="number" {...register("num_coats")} />
        </div>
      </div>

      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" {...register("paint_ceiling")} className="size-4" />
        Peindre le plafond
      </label>

      {serverError && <p className="text-sm text-destructive">{serverError}</p>}

      <Button type="submit" disabled={isSubmitting} className="w-fit">
        {isSubmitting ? "Création..." : "Créer le projet"}
      </Button>
    </form>
  );
}
