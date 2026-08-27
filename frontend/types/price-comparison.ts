export interface PriceOption {
  product_id: string;
  store_name: string;
  product_name: string;
  unit_price: number;
  currency: string;
  quantity: number;
  total_price: number;
  availability: boolean;
  url: string;
  scraped_at: string;
}

export interface MaterialPriceComparison {
  material_id: string;
  material_name: string;
  quantity: number;
  unit: string;
  options: PriceOption[];
}

export interface StoreScenario {
  store_name: string;
  total_price: number;
  currency: string;
  covers_all_materials: boolean;
  missing_materials: string[];
}

export interface PriceComparisonResult {
  materials: MaterialPriceComparison[];
  cheapest_mixed_total: number | null;
  same_store_scenarios: StoreScenario[];
  best_same_store: StoreScenario | null;
  savings_vs_most_expensive_single_store: number | null;
}
