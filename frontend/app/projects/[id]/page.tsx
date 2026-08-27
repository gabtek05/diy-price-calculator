import { notFound } from "next/navigation";

import { auth } from "@/auth";
import { ApiError, apiFetch } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import type { ProjectWithMaterials } from "@/types/project";

import { ProjectActions } from "./project-actions";

const PROJECT_TYPE_LABELS: Record<string, string> = {
  peinture: "Peinture",
  carrelage: "Carrelage",
  parquet: "Parquet",
  isolation: "Isolation",
  placo: "Placo",
};

const CATEGORY_LABELS: Record<string, string> = {
  gros_oeuvre: "Gros œuvre",
  second_oeuvre: "Second œuvre",
  finitions: "Finitions",
  outillage: "Outillage",
};

function groupByCategory(materials: ProjectWithMaterials["materials"]) {
  const groups = new Map<string, ProjectWithMaterials["materials"]>();
  for (const material of materials) {
    const group = groups.get(material.category) ?? [];
    group.push(material);
    groups.set(material.category, group);
  }
  return groups;
}

export default async function ProjectDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const session = await auth();
  const token = session!.accessToken;

  let project: ProjectWithMaterials;
  try {
    project = await apiFetch<ProjectWithMaterials>(`/projects/${id}`, { token });
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }
    throw error;
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <Card>
        <CardHeader>
          <CardTitle>{project.name}</CardTitle>
          <CardDescription>
            {PROJECT_TYPE_LABELS[project.type] ?? project.type}
            {project.location_postal_code ? ` · ${project.location_postal_code}` : ""}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-6">
          <ProjectActions project={project} token={token} />

          <div>
            <h2 className="font-medium">Liste de matériaux</h2>
            {project.materials.length === 0 ? (
              <p className="mt-1 text-sm text-muted-foreground">
                Aucun matériau calculé pour ce type de projet.
              </p>
            ) : (
              <div className="mt-3 flex flex-col gap-4">
                {Array.from(groupByCategory(project.materials)).map(([category, materials]) => (
                  <div key={category}>
                    <h3 className="text-sm font-medium text-muted-foreground">
                      {CATEGORY_LABELS[category] ?? category}
                    </h3>
                    <ul className="mt-1 flex flex-col gap-1">
                      {materials.map((material) => (
                        <li key={material.id} className="text-sm">
                          <span className="font-medium">
                            {material.quantity} {material.unit}
                          </span>{" "}
                          — {material.name}
                          {material.notes && (
                            <span className="block text-xs text-muted-foreground">
                              {material.notes}
                            </span>
                          )}
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
