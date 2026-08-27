import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { PriceComparisonResult } from "@/types/price-comparison";

import { PriceComparisonSection } from "./price-comparison-section";

function makeOption(overrides: Partial<PriceComparisonResult["materials"][0]["options"][0]> = {}) {
  return {
    product_id: "p1",
    store_name: "Hubo",
    product_name: "Peinture blanche 10L",
    unit_price: 28,
    currency: "EUR",
    quantity: 12.5,
    total_price: 350,
    availability: true,
    url: "https://hubo.be/p/1",
    scraped_at: "2026-01-01T00:00:00Z",
    ...overrides,
  };
}

describe("PriceComparisonSection", () => {
  it("shows the empty state when no material has any priced option", () => {
    const comparison: PriceComparisonResult = {
      materials: [
        { material_id: "m1", material_name: "Peinture", quantity: 12.5, unit: "L", options: [] },
      ],
      cheapest_mixed_total: null,
      same_store_scenarios: [],
      best_same_store: null,
      savings_vs_most_expensive_single_store: null,
    };

    render(<PriceComparisonSection comparison={comparison} />);

    expect(screen.getByText(/Aucun prix disponible/)).toBeInTheDocument();
    expect(screen.queryByText("Le moins cher")).not.toBeInTheDocument();
  });

  it("hides scenario cards but shows the table for a partial match", () => {
    const comparison: PriceComparisonResult = {
      materials: [
        {
          material_id: "m1",
          material_name: "Peinture",
          quantity: 12.5,
          unit: "L",
          options: [makeOption()],
        },
        {
          material_id: "m2",
          material_name: "Sous-couche",
          quantity: 7.5,
          unit: "L",
          options: [],
        },
      ],
      cheapest_mixed_total: null,
      same_store_scenarios: [],
      best_same_store: null,
      savings_vs_most_expensive_single_store: null,
    };

    render(<PriceComparisonSection comparison={comparison} />);

    expect(screen.queryByText("Le moins cher")).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /Peinture/ })).toBeInTheDocument();
    expect(screen.getByText("Hubo")).toBeInTheDocument();
    // The material with no options must not appear in the table at all.
    expect(screen.queryByText(/Sous-couche/)).not.toBeInTheDocument();
  });

  it("shows both scenario cards when a full comparison is available", () => {
    const comparison: PriceComparisonResult = {
      materials: [
        {
          material_id: "m1",
          material_name: "Peinture",
          quantity: 12.5,
          unit: "L",
          options: [makeOption({ store_name: "Hubo", total_price: 350 })],
        },
      ],
      cheapest_mixed_total: 350,
      same_store_scenarios: [
        {
          store_name: "Hubo",
          total_price: 350,
          currency: "EUR",
          covers_all_materials: true,
          missing_materials: [],
        },
        {
          store_name: "Brico",
          total_price: 400,
          currency: "EUR",
          covers_all_materials: true,
          missing_materials: [],
        },
      ],
      best_same_store: {
        store_name: "Hubo",
        total_price: 350,
        currency: "EUR",
        covers_all_materials: true,
        missing_materials: [],
      },
      savings_vs_most_expensive_single_store: 50,
    };

    render(<PriceComparisonSection comparison={comparison} />);

    expect(screen.getByText("Le moins cher")).toBeInTheDocument();
    expect(screen.getByText("Tout chez Hubo")).toBeInTheDocument();
    expect(screen.getByText(/Économie potentielle.*50,00/)).toBeInTheDocument();
  });
});
