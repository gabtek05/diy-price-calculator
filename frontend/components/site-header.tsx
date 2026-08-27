import Link from "next/link";

import { Button } from "@/components/ui/button";

export function SiteHeader() {
  return (
    <header className="border-b">
      <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
        <Link href="/" className="font-semibold">
          DIY Price Calculator
        </Link>
        <nav className="flex items-center gap-2">
          <Button asChild variant="ghost" size="sm">
            <Link href="/dashboard">Tableau de bord</Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link href="/auth/login">Connexion</Link>
          </Button>
          <Button asChild size="sm">
            <Link href="/auth/signup">Créer un compte</Link>
          </Button>
        </nav>
      </div>
    </header>
  );
}
