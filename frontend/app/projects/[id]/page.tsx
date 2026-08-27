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
                Le calcul des matériaux nécessaires (peinture, carrelage) arrive dans une
                prochaine phase.
              </p>
            ) : (
              <ul className="mt-2 list-disc pl-5 text-sm">
                {project.materials.map((material) => (
                  <li key={material.id}>
                    {material.name} — {material.quantity} {material.unit}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
