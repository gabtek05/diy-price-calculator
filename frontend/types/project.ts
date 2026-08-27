export type ProjectType = "peinture" | "carrelage" | "parquet" | "isolation" | "placo";

export interface ProjectMaterial {
  id: string;
  material_template_id: string;
  name: string;
  category: string;
  quantity: number;
  unit: string;
  calculation_notes: string | null;
  user_notes: string | null;
  is_purchased: boolean;
}

export interface Project {
  id: string;
  type: ProjectType;
  name: string;
  description: string | null;
  location_postal_code: string | null;
  location_country: string;
  params: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ProjectWithMaterials extends Project {
  materials: ProjectMaterial[];
}
