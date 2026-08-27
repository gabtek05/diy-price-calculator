import Link from "next/link";
import { Plus } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

// Project list wired to GET /api/v1/projects in Phase 1.
export default function DashboardPage() {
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

      <Card className="mt-8">
        <CardHeader>
          <CardTitle>Aucun projet pour l&apos;instant</CardTitle>
          <CardDescription>
            Créez votre premier projet pour obtenir une liste de matériaux et comparer les prix.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Button asChild variant="outline">
            <Link href="/projects/new">Créer un projet</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
