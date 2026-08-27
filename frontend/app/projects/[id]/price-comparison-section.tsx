import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import type { PriceComparisonResult } from "@/types/price-comparison";

function formatEur(amount: number): string {
  return new Intl.NumberFormat("fr-BE", { style: "currency", currency: "EUR" }).format(amount);
}

export function PriceComparisonSection({ comparison }: { comparison: PriceComparisonResult }) {
  const hasAnyOptions = comparison.materials.some((m) => m.options.length > 0);

  if (!hasAnyOptions) {
    return (
      <div>
        <h2 className="font-medium">Comparateur de prix</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Aucun prix disponible pour le moment — les prix sont mis à jour périodiquement par
          scraping des enseignes partenaires.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h2 className="font-medium">Comparateur de prix</h2>

      {(comparison.cheapest_mixed_total !== null || comparison.best_same_store) && (
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          {comparison.cheapest_mixed_total !== null && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Le moins cher</CardTitle>
                <CardDescription>En mélangeant les enseignes</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-semibold">
                  {formatEur(comparison.cheapest_mixed_total)}
                </p>
              </CardContent>
            </Card>
          )}
          {comparison.best_same_store && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">
                  Tout chez {comparison.best_same_store.store_name}
                </CardTitle>
                <CardDescription>
                  {comparison.savings_vs_most_expensive_single_store
                    ? `Économie potentielle : ${formatEur(comparison.savings_vs_most_expensive_single_store)}`
                    : "Enseigne unique la moins chère"}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-semibold">
                  {formatEur(comparison.best_same_store.total_price)}
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      <div className="mt-4 flex flex-col gap-4">
        {comparison.materials
          .filter((m) => m.options.length > 0)
          .map((material) => (
            <div key={material.material_id}>
              <h3 className="text-sm font-medium">
                {material.material_name}{" "}
                <span className="text-muted-foreground">
                  ({material.quantity} {material.unit})
                </span>
              </h3>
              <div className="mt-1 overflow-x-auto">
                <table className="w-full text-sm">
                  <tbody className="divide-y">
                    {material.options.map((option, index) => (
                      <tr key={option.product_id} className={index === 0 ? "font-medium" : ""}>
                        <td className="py-1 pr-3">{option.store_name}</td>
                        <td className="py-1 pr-3 text-muted-foreground">{option.product_name}</td>
                        <td className="py-1 pr-3">
                          {option.availability ? "" : "(rupture) "}
                          {formatEur(option.total_price)}
                        </td>
                        <td className="py-1">
                          <a
                            href={option.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-primary underline-offset-4 hover:underline"
                          >
                            Voir
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}
      </div>
    </div>
  );
}
