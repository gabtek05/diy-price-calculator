import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

const PROJECT_TYPES = [
  { id: "peinture", label: "Peinture", available: true },
  { id: "carrelage", label: "Carrelage", available: true },
  { id: "parquet", label: "Parquet", available: false },
  { id: "isolation", label: "Isolation", available: false },
  { id: "placo", label: "Placo", available: false },
] as const;

// Type-specific wizard forms (React Hook Form + Zod) and the POST /projects
// call land in Phase 2, alongside the peinture/carrelage calculators.
export default function NewProjectPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-semibold">Nouveau projet</h1>
      <p className="text-muted-foreground">Choisissez le type de travaux à réaliser.</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {PROJECT_TYPES.map((type) => (
          <Card key={type.id} className={!type.available ? "opacity-60" : undefined}>
            <CardHeader>
              <CardTitle>{type.label}</CardTitle>
              <CardDescription>{type.available ? "Disponible" : "Bientôt disponible"}</CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
        ))}
      </div>
    </div>
  );
}
