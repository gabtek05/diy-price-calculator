"use client";

import { useState } from "react";

import { cn } from "@/lib/utils";

import { CarrelageForm } from "./carrelage-form";
import { PeintureForm } from "./peinture-form";

const PROJECT_TYPES = [
  { id: "peinture", label: "Peinture", available: true },
  { id: "carrelage", label: "Carrelage", available: true },
  { id: "parquet", label: "Parquet", available: false },
  { id: "isolation", label: "Isolation", available: false },
  { id: "placo", label: "Placo", available: false },
] as const;

type AvailableType = "peinture" | "carrelage";

export function NewProjectForm({ token }: { token: string }) {
  const [selectedType, setSelectedType] = useState<AvailableType>("peinture");

  return (
    <div className="flex flex-col gap-8">
      <div>
        <p className="mb-2 text-sm font-medium">Type de projet</p>
        <div className="grid gap-3 sm:grid-cols-2">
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

      {selectedType === "peinture" ? (
        <PeintureForm key="peinture" token={token} />
      ) : (
        <CarrelageForm key="carrelage" token={token} />
      )}
    </div>
  );
}
