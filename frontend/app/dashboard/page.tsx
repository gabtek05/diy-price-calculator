import Link from "next/link";
import { Plus } from "lucide-react";

import { auth } from "@/auth";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import type { Project } from "@/types/project";

const PROJECT_TYPE_LABELS: Record<string, string> = {
  peinture: "Peinture",
  carrelage: "Carrelage",
  parquet: "Parquet",
  isolation: "Isolation",
  placo: "Placo",
};

export default async function DashboardPage() {
  const session = await auth();
  const projects = await apiFetch<Project[]>("/projects", { token: session!.accessToken });

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Mes projets</h1>
          <p className="text-muted-foreground">Vos travaux de bricolage, au même endroit.</p>
        </div>
        <Button asChild>
          <Link href="/projects/new">
            <Plus /> Nouveau projet
          </Link>
        </Button>
      </div>

      {projects.length === 0 ? (
        <Card className="mt-8">
          <CardHeader>
            <CardTitle>Aucun projet pour l&apos;instant</CardTitle>
            <CardDescription>
              Créez votre premier projet pour obtenir une liste de matériaux et comparer les
              prix.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button asChild variant="outline">
              <Link href="/projects/new">Créer un projet</Link>
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {projects.map((project) => (
            <Link key={project.id} href={`/projects/${project.id}`}>
              <Card className="transition-colors hover:bg-accent/50">
                <CardHeader>
                  <CardTitle>{project.name}</CardTitle>
                  <CardDescription>
                    {PROJECT_TYPE_LABELS[project.type] ?? project.type}
                    {project.location_postal_code ? ` · ${project.location_postal_code}` : ""}
                  </CardDescription>
                </CardHeader>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
