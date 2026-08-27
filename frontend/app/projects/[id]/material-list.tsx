"use client";

import { useState } from "react";

import { apiFetch } from "@/lib/api";
import type { ProjectMaterial } from "@/types/project";

const CATEGORY_LABELS: Record<string, string> = {
  gros_oeuvre: "Gros œuvre",
  second_oeuvre: "Second œuvre",
  finitions: "Finitions",
  outillage: "Outillage",
};

function groupByCategory(materials: ProjectMaterial[]) {
  const groups = new Map<string, ProjectMaterial[]>();
  for (const material of materials) {
    const group = groups.get(material.category) ?? [];
    group.push(material);
    groups.set(material.category, group);
  }
  return groups;
}

function MaterialRow({
  material,
  projectId,
  token,
  onChange,
}: {
  material: ProjectMaterial;
  projectId: string;
  token: string;
  onChange: (updated: ProjectMaterial) => void;
}) {
  const [noteValue, setNoteValue] = useState(material.user_notes ?? "");
  const [error, setError] = useState<string | null>(null);

  async function patch(body: Partial<Pick<ProjectMaterial, "is_purchased" | "user_notes">>) {
    try {
      const updated = await apiFetch<ProjectMaterial>(
        `/projects/${projectId}/materials/${material.id}`,
        { method: "PATCH", token, body: JSON.stringify(body) }
      );
      onChange(updated);
      setError(null);
    } catch {
      setError("Échec de la mise à jour, réessayez.");
    }
  }

  return (
    <li className="flex flex-col gap-1 py-1.5">
      <label className="flex items-start gap-2 text-sm">
        <input
          type="checkbox"
          className="mt-0.5 size-4"
          checked={material.is_purchased}
          onChange={(e) => patch({ is_purchased: e.target.checked })}
        />
        <span className={material.is_purchased ? "text-muted-foreground line-through" : ""}>
          <span className="font-medium">
            {material.quantity} {material.unit}
          </span>{" "}
          — {material.name}
        </span>
      </label>
      {material.calculation_notes && (
        <p className="ml-6 text-xs text-muted-foreground">{material.calculation_notes}</p>
      )}
      <input
        value={noteValue}
        onChange={(e) => setNoteValue(e.target.value)}
        onBlur={() => {
          if (noteValue !== (material.user_notes ?? "")) {
            patch({ user_notes: noteValue || null });
          }
        }}
        placeholder="Ajouter une note (ex. enseigne, prix)"
        className="ml-6 h-7 rounded-md border border-input bg-transparent px-2 text-xs shadow-xs"
      />
      {error && <p className="ml-6 text-xs text-destructive">{error}</p>}
    </li>
  );
}

export function MaterialList({
  projectId,
  token,
  initialMaterials,
}: {
  projectId: string;
  token: string;
  initialMaterials: ProjectMaterial[];
}) {
  const [materials, setMaterials] = useState(initialMaterials);

  function handleChange(updated: ProjectMaterial) {
    setMaterials((prev) => prev.map((m) => (m.id === updated.id ? updated : m)));
  }

  if (materials.length === 0) {
    return (
      <p className="mt-1 text-sm text-muted-foreground">
        Aucun matériau calculé pour ce type de projet.
      </p>
    );
  }

  return (
    <div className="mt-3 flex flex-col gap-4">
      {Array.from(groupByCategory(materials)).map(([category, categoryMaterials]) => (
        <div key={category}>
          <h3 className="text-sm font-medium text-muted-foreground">
            {CATEGORY_LABELS[category] ?? category}
          </h3>
          <ul className="mt-1 divide-y">
            {categoryMaterials.map((material) => (
              <MaterialRow
                key={material.id}
                material={material}
                projectId={projectId}
                token={token}
                onChange={handleChange}
              />
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
