"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";
import { ApiError, apiFetch } from "@/lib/api";
import type { Project } from "@/types/project";

const PROJECT_TYPES = [
  { id: "peinture", label: "Peinture", available: true },
  { id: "carrelage", label: "Carrelage", available: true },
  { id: "parquet", label: "Parquet", available: false },
  { id: "isolation", label: "Isolation", available: false },
  { id: "placo", label: "Placo", available: false },
] as const;

const newProjectSchema = z.object({
  name: z.string().min(1, "Le nom est requis"),
  location_postal_code: z.string().optional(),
});

type NewProjectValues = z.infer<typeof newProjectSchema>;
type AvailableType = "peinture" | "carrelage";

export function NewProjectForm({ token }: { token: string }) {
  const router = useRouter();
  const [selectedType, setSelectedType] = useState<AvailableType>("peinture");
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<NewProjectValues>({ resolver: zodResolver(newProjectSchema) });

  async function onSubmit(values: NewProjectValues) {
    setServerError(null);
    try {
      // Type-specific inputs (dimensions, tile format...) and the material
      // calculation are added to `params` in Phase 2; the project is created
      // with empty params for now.
      const project = await apiFetch<Project>("/projects", {
        method: "POST",
        token,
        body: JSON.stringify({ ...values, type: selectedType, params: {} }),
      });
      router.push(`/projects/${project.id}`);
      router.refresh();
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : "Une erreur est survenue.");
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-6">
      <div>
        <Label>Type de projet</Label>
        <div className="mt-2 grid gap-3 sm:grid-cols-2">
          {PROJECT_TYPES.map((type) => (
            <button
              key={type.id}
              type="button"
              disabled={!type.available}
              onClick={() => type.available && setSelectedType(type.id)}
              className={cn(
                "rounded-xl border p-4 text-left transition-colors",
                type.available ? "cursor-pointer hover:bg-accent/50" : "cursor-not-allowed opacity-60",
                selectedType === type.id && "border-primary bg-accent/50"
              )}
            >
              <p className="font-medium">{type.label}</p>
              <p className="text-sm text-muted-foreground">
                {type.available ? "Disponible" : "Bientôt disponible"}
              </p>
            </button>
          ))}
        </div>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="name">Nom du projet</Label>
        <Input id="name" placeholder="Ex. Salon" {...register("name")} />
        {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="location_postal_code">Code postal (optionnel)</Label>
        <Input id="location_postal_code" placeholder="1000" {...register("location_postal_code")} />
      </div>

      {serverError && <p className="text-sm text-destructive">{serverError}</p>}

      <Button type="submit" disabled={isSubmitting} className="w-fit">
        {isSubmitting ? "Création..." : "Créer le projet"}
      </Button>
    </form>
  );
}
