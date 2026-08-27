"use client";

import { useEffect } from "react";

import { Button } from "@/components/ui/button";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <div className="mx-auto flex min-h-[60vh] max-w-md flex-col items-center justify-center px-4 text-center">
      <h1 className="text-xl font-semibold">Une erreur est survenue</h1>
      <p className="mt-2 text-sm text-muted-foreground">
        Quelque chose s&apos;est mal passé. Vous pouvez réessayer ou revenir plus tard.
      </p>
      <Button className="mt-6" onClick={() => reset()}>
        Réessayer
      </Button>
    </div>
  );
}
