"use client";

import { useState } from "react";
import { Download } from "lucide-react";

import { Button } from "@/components/ui/button";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// A plain <a href> can't carry an Authorization header, so the PDF is
// fetched client-side and handed to the browser as a Blob download.
export function ExportPdfButton({
  projectId,
  projectName,
  token,
}: {
  projectId: string;
  projectName: string;
  token: string;
}) {
  const [isDownloading, setIsDownloading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleExport() {
    setIsDownloading(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/export.pdf`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error("Export failed");

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${projectName.toLowerCase().replace(/\s+/g, "-")}.pdf`;
      link.click();
      URL.revokeObjectURL(url);
    } catch {
      setError("Échec de l'export PDF.");
    } finally {
      setIsDownloading(false);
    }
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <Button variant="outline" onClick={handleExport} disabled={isDownloading}>
        <Download /> {isDownloading ? "Export..." : "Exporter en PDF"}
      </Button>
      {error && <p className="text-sm text-destructive">{error}</p>}
    </div>
  );
}
