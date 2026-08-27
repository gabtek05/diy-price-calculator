import { notFound } from "next/navigation";

import { auth } from "@/auth";
import { ApiError, apiFetch } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import type { PriceComparisonResult } from "@/types/price-comparison";
import type { ProjectWithMaterials } from "@/types/project";

import { ExportPdfButton } from "./export-pdf-button";
import { MaterialList } from "./material-list";
import { PriceComparisonSection } from "./price-comparison-section";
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
  let priceComparison: PriceComparisonResult;
  try {
    [project, priceComparison] = await Promise.all([
      apiFetch<ProjectWithMaterials>(`/projects/${id}`, { token }),
      apiFetch<PriceComparisonResult>(`/projects/${id}/price-comparison`, { token }),
    ]);
  } catch (error) {
    // 404: no project with this id. 422: `id` isn't a valid UUID at all
    // (e.g. a mistyped or stale URL) -- GET /projects/{id} has no request
    // body to fail validation on, so 422 here can only mean a malformed id,
    // which should present as "not found" too rather than a hard error.
    if (error instanceof ApiError && (error.status === 404 || error.status === 422)) {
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
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <ProjectActions project={project} token={token} />
            <ExportPdfButton projectId={project.id} projectName={project.name} token={token} />
          </div>

          <div>
            <h2 className="font-medium">Liste de matériaux</h2>
            <MaterialList
              projectId={project.id}
              token={token}
              initialMaterials={project.materials}
            />
          </div>

          <PriceComparisonSection comparison={priceComparison} />
        </CardContent>
      </Card>
    </div>
  );
}
