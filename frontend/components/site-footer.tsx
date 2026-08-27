import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="border-t">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4 text-xs text-muted-foreground">
        <span>DIY Price Calculator</span>
        <Link href="/mentions-legales" className="hover:underline">
          Mentions légales
        </Link>
      </div>
    </footer>
  );
}
