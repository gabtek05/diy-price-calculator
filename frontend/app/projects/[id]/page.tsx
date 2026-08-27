import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

// Fetches GET /api/v1/projects/{id} and renders materials + purchase list +
// price comparison. Built out across Phases 2-5.
export default async function ProjectDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <Card>
        <CardHeader>
          <CardTitle>Projet {id}</CardTitle>
          <CardDescription>
            Résumé, matériaux, liste d&apos;achat et comparateur de prix arrivent dans les
            prochaines phases.
          </CardDescription>
        </CardHeader>
        <CardContent />
      </Card>
    </div>
  );
}
