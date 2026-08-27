import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

const PROJECT_TYPES = [
  { name: "Peinture", description: "Calculez litres de peinture, sous-couche et rouleaux." },
  { name: "Carrelage", description: "Surface, colle, joints et marge de perte incluses." },
  { name: "Parquet", description: "Bientôt disponible." },
  { name: "Isolation", description: "Bientôt disponible." },
  { name: "Placo", description: "Bientôt disponible." },
];

export default function LandingPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-16">
      <section className="text-center">
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          Calculez vos matériaux.
          <br />
          Comparez les prix. Achetez malin.
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-muted-foreground">
          Décrivez votre projet de bricolage, obtenez la liste de matériaux nécessaires et
          comparez les prix chez plusieurs enseignes avant d&apos;acheter.
        </p>
        <div className="mt-8 flex justify-center gap-3">
          <Button asChild size="lg">
            <Link href="/auth/signup">Commencer gratuitement</Link>
          </Button>
          <Button asChild size="lg" variant="outline">
            <Link href="/dashboard">Voir la démo</Link>
          </Button>
        </div>
      </section>

      <section className="mt-20 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {PROJECT_TYPES.map((type) => (
          <Card key={type.name}>
            <CardHeader>
              <CardTitle>{type.name}</CardTitle>
              <CardDescription>{type.description}</CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
        ))}
      </section>
    </div>
  );
}
