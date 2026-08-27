export default function MentionsLegalesPage() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <h1 className="text-2xl font-semibold">Mentions légales</h1>

      <div className="mt-6 flex flex-col gap-4 text-sm text-muted-foreground">
        <section>
          <h2 className="font-medium text-foreground">Origine des prix et des matériaux</h2>
          <p className="mt-1">
            Les quantités de matériaux affichées sont calculées à partir de ratios standards du
            secteur du bricolage et de vos dimensions renseignées ; elles constituent une
            estimation et doivent être vérifiées avant tout achat.
          </p>
          <p className="mt-1">
            Les prix affichés sont collectés automatiquement (scraping) depuis les pages
            publiques des sites des enseignes partenaires, à intervalles réguliers. Ils peuvent
            avoir changé depuis la dernière collecte, différer du prix en magasin, ou être
            temporairement indisponibles pour un produit donné. DIY Price Calculator ne peut
            être tenu responsable des écarts entre les prix affichés et les prix réels au moment
            de l&apos;achat.
          </p>
        </section>

        <section>
          <h2 className="font-medium text-foreground">Données collectées</h2>
          <p className="mt-1">
            Le scraping des enseignes partenaires ne collecte que des informations publiques de
            fiche produit (nom, prix, disponibilité, URL) — aucune donnée personnelle n&apos;est
            collectée sur ces sites.
          </p>
        </section>

        <section>
          <h2 className="font-medium text-foreground">Compte utilisateur</h2>
          <p className="mt-1">
            Les données de compte (email, mot de passe) sont utilisées uniquement pour gérer
            votre accès et vos projets sur DIY Price Calculator.
          </p>
        </section>
      </div>
    </div>
  );
}
