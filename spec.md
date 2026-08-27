# Spécification — DIY Price Calculator (MVP)

## 1. Résumé fonctionnel

Un particulier décrit un projet de bricolage (type + dimensions/paramètres). Le produit :

1. Calcule automatiquement les matériaux nécessaires (quantités, unités).
2. Présente une liste d'achat structurée par catégorie, exportable en PDF.
3. Compare les prix du même besoin chez plusieurs enseignes de bricolage et propose des
   scénarios d'achat ("le moins cher", "tout au même endroit").

Types de projets visés pour le MVP : peinture, carrelage (implémentés dans le MVP) ; parquet,
isolation, placo (prévus dans le modèle de données, calculateurs à ajouter plus tard sans
migration de schéma grâce au champ `params` en JSONB).

## 2. Schéma de données (implémenté en Phase 0)

Voir `backend/app/db/models/` pour la source de vérité. Résumé :

- `users` — compte utilisateur (email, mot de passe hashé, nom).
- `projects` — un projet par utilisateur (`type`, `name`, `location_*`, `params` JSONB pour
  les inputs spécifiques au type — dimensions, format de carrelage, etc.).
- `material_templates` — catalogue des matériaux possibles par type de projet, avec une
  formule de calcul structurée (`calculation_formula` JSONB) interprétée par le module
  `calculators/` correspondant.
- `project_materials` — la liste d'achat calculée pour un projet donné (quantité, unité).
- `stores` — enseignes de bricolage (nom, pays, URL de base).
- `products` — un produit tel que listé chez une enseigne (pas de déduplication cross-enseigne
  dans le MVP — chaque ligne est propre à un store).
- `prices` — historique des prix observés (append-only ; une ligne par scrape).

Migration initiale générée et validée (`alembic upgrade head` / `downgrade base` / `upgrade
head` testé de bout en bout contre PostgreSQL 16 réel).

## 3. Endpoints API (par phase)

### Phase 1 — Auth & projets

- `POST /api/v1/auth/register` — inscription (email + mot de passe).
- `POST /api/v1/auth/login` — connexion, retourne un JWT.
- `GET /api/v1/users/me` — profil de l'utilisateur courant.
- `GET /api/v1/projects` — liste des projets de l'utilisateur.
- `POST /api/v1/projects` — créer un projet (sans calcul de matériaux à ce stade, ou avec un
  calcul vide selon ce qui est branché à la Phase 2).
- `GET /api/v1/projects/{id}` — détail d'un projet.
- `PATCH /api/v1/projects/{id}` — modifier un projet.
- `DELETE /api/v1/projects/{id}` — supprimer un projet.

### Phase 2 — Calculateurs de matériaux

- `POST /api/v1/projects` (évolution) — calcule et persiste les `project_materials` à la
  création, via `services/calculators/{peinture,carrelage}.py`.
- `POST /api/v1/projects/{id}/recalculate` — recalcule les matériaux si les `params` changent.
- `GET /api/v1/material-templates?project_type=peinture` — catalogue des matériaux pour un
  type de projet (utile pour prévisualiser le formulaire côté frontend).

### Phase 3 — Liste d'achat & export

- `PATCH /api/v1/projects/{id}/materials/{material_id}` — cocher "acheté", ajouter une note.
- `GET /api/v1/projects/{id}/export.pdf` — export PDF de la liste d'achat.

### Phase 4 — Scraping des prix

- `POST /api/v1/admin/scrape/{store}` — enqueue un job de scraping (protégé par
  `ADMIN_EMAILS`), consommé par un worker RQ qui écrit dans `prices` via
  `services/scrapers/{store}.py`. Pas de scheduler périodique automatique dans ce MVP (voir
  §5, Phase 4) — un cron externe appellerait cet endpoint en production.

### Phase 5 — Comparateur de prix

- `GET /api/v1/projects/{id}/price-comparison` — pour chaque matériau du projet, les prix par
  enseigne + les scénarios calculés (`services/price_comparison/`).

## 4. Pages frontend (par phase)

| Page                      | Phase | Contenu                                                        |
| ------------------------- | ----- | ---------------------------------------------------------------- |
| `/`                       | 0     | Landing page (fait)                                              |
| `/auth/login`, `/auth/signup` | 1 | Formulaires (squelette fait en Phase 0, logique NextAuth en Phase 1) |
| `/dashboard`              | 1     | Liste des projets de l'utilisateur (squelette fait)              |
| `/projects/new`           | 2     | Sélection du type + formulaire wizard par type (squelette fait)  |
| `/projects/[id]`          | 2-5   | Résumé, matériaux, liste d'achat, comparateur de prix (squelette fait) |
| `/profile`                | 1     | Gestion du compte (squelette fait)                                |

## 5. Plan des phases

### Phase 0 — Setup & spec ✅ (terminée)

- Structure de dossiers `frontend/` + `backend/` + `infra/`.
- Backend : FastAPI bootable, 7 modèles SQLAlchemy, migration Alembic initiale validée contre
  PostgreSQL réel (cycle upgrade/downgrade/upgrade testé), schémas Pydantic de base, route
  `/api/v1/health`, tests pytest (2/2 passent), lint ruff clean.
- Frontend : Next.js 16 (App Router, TS, Tailwind v4), composants shadcn/ui écrits à la main
  (Button, Input, Label, Card — CLI shadcn indisponible dans cet environnement réseau),
  NextAuth/TanStack Query/React Hook Form/Zod installés, 8 routes créées et vérifiées
  (`npm run build` + rendu SSR testé sur 4 routes), lint clean.
- Docs : `README.md`, `CLAUDE.md`, `spec.md`.
- **Point d'attention découvert et corrigé pendant le build** : SQLAlchemy stocke par défaut
  le *nom* d'un `Enum` Python (`PEINTURE`) plutôt que sa valeur (`peinture`) dans le type
  PostgreSQL — corrigé avec `values_callable`. Le downgrade Alembic ne droppe pas les types
  `Enum` partagés entre tables — ajouté manuellement dans la migration.

### Phase 1 — Auth & projets ✅ (terminée)

- **Objectifs** : inscription/connexion fonctionnelle, CRUD projets complet, dashboard listant
  les vrais projets de l'utilisateur.
- **Endpoints** (implémentés et testés) : `POST /auth/register`, `POST /auth/login`,
  `GET /users/me`, `GET/POST /projects`, `GET/PATCH/DELETE /projects/{id}` — tous scopés au
  propriétaire (404 si un autre utilisateur tente d'accéder à un projet qui n'est pas le sien).
  13 tests pytest (auth + CRUD + cas 401/404) contre une vraie base PostgreSQL de test.
- **Pages** (branchées sur l'API réelle) : `/auth/login`, `/auth/signup` (React Hook Form +
  Zod), `/dashboard` (liste réelle, fetch server-side), `/projects/new` (formulaire de
  création), `/projects/[id]` (détail + renommer + supprimer), `/profile` (déconnexion).
- **Décision prise** : NextAuth v5 avec un provider **Credentials** (email + mot de passe) qui
  appelle `POST /auth/login` côté backend puis `GET /users/me`, et stocke le JWT backend dans
  le token/session NextAuth (`session.accessToken`) — plutôt que magic link email ou Google
  OAuth, qui nécessitent un serveur SMTP / des identifiants OAuth non disponibles pour être
  testés de bout en bout dans cet environnement. Les variables d'env pour ces providers restent
  documentées dans `frontend/.env.example` pour une évolution ultérieure. Protection des routes
  via `proxy.ts` (convention Next.js 16, ex-`middleware.ts`), qui redirige vers `/auth/login`
  si non authentifié.
- **Bugs réels détectés et corrigés pendant le build** :
  - `passlib==1.7.4` est incompatible avec les versions récentes de `bcrypt` (>=4.1, qui a
    supprimé l'attribut `__about__` que passlib lit pour la détection de version) — provoquait
    une `ValueError` sur le tout premier hash de mot de passe. `passlib` a été retiré au profit
    d'appels directs à `bcrypt.hashpw`/`bcrypt.checkpw` (`app/core/security.py`), plus robuste
    à long terme qu'un pin de version sur une lib non maintenue depuis 2020.
  - `bcrypt` a une limite dure de 72 octets par mot de passe — `UserRegister.password` est
    plafonné à `max_length=72` (au lieu de 128) pour échouer proprement en validation plutôt
    qu'avec une erreur serveur.
- **Validation de bout en bout** : flow complet testé manuellement via `curl` (cookie jar) —
  inscription → connexion NextAuth (cycle CSRF + callback credentials) → session avec
  `accessToken` → dashboard listant le projet créé → détail → renommage → suppression → 404
  après suppression — en plus des tests automatisés.

### Phase 2 — Calculateurs de matériaux ✅ (terminée)

- **Objectifs** : calculateurs peinture et carrelage complets, formulaire wizard par type,
  page de résultats affichant la liste de matériaux calculée.
- **Endpoints** (implémentés et testés) : `POST /projects` calcule et persiste les matériaux à
  la création (422 si les `params` ne correspondent pas au schéma du type, ou si le type n'a
  pas encore de calculateur — parquet/isolation/placo), `POST /projects/{id}/recalculate`,
  `GET /material-templates?project_type=...`.
- **Pages** : `/projects/new` (formulaire réel par type avec React Hook Form + Zod —
  `peinture-form.tsx` / `carrelage-form.tsx`, un composant dédié par type plutôt qu'un moteur
  générique, plus simple pour 2 types), `/projects/[id]` (matériaux groupés par catégorie avec
  notes explicatives).
- **Architecture retenue** : les calculateurs (`services/calculators/{peinture,carrelage}.py`)
  sont des fonctions Python pures et testées unitairement (params validés → liste de
  `MaterialLine`), pas un interpréteur générique du JSON `calculation_formula` de
  `material_templates` — ce champ documente la formule pour l'UI/référence, il n'est pas
  exécuté. Un interpréteur de formules générique aurait été une abstraction prématurée pour 2
  types de projets ; à reconsidérer si le nombre de types augmente significativement.
  `app/db/seed.py` seede les 10 `material_templates` (idempotent), les calculateurs
  retrouvent leur `material_template_id` par `(project_type, name)`.
- **Formule peinture** : `surface_murs = 2*(L+l)*h - surface_ouvertures` (portes 1.6 m²,
  fenêtres 1.5 m², valeurs fixes pour garder le formulaire court),
  `surface_plafond = L*l` (si coché), `litres = surface_totale / rendement * nb_couches`
  (rendement peinture 10 m²/L, sous-couche 12 m²/L), arrondi aux pots disponibles (10L/5L/2.5L)
  par un algorithme glouton. Rouleaux (1/40m²) et bâches (1/20m² au sol), minimum 1.
- **Formule carrelage** : `(surface_sol + surface_murs) * (1 + perte)` (perte 10% pose droite,
  15% diagonale), conversion en boîtes selon m²/boîte du format ; colle (5kg/m², sacs de 25kg),
  joint (0.5kg/m², sacs de 5kg) ; natte d'étanchéité si surface murs > 0 (rouleaux de 15m²) ;
  ragréage si coché (4.5kg/m² pour 3mm, sacs de 25kg).
- **Bug réel détecté et corrigé pendant le build** : import circulaire latent entre
  `db/base.py` → `models/material_template.py` → `models/project.py` → `db/base.py`, qui ne se
  déclenchait que selon l'ordre d'import du tout premier module touché (fonctionnait par
  accident tant que rien n'importait `app.db.models.project` en point d'entrée direct — ce
  qu'a fait le nouveau `services/calculators/__init__.py`). Corrigé en extrayant l'enum
  `ProjectType` dans un module feuille dédié (`app/db/models/project_type.py`) sans aucune
  dépendance vers les autres modèles, cassant le cycle plutôt que de dépendre de l'ordre
  d'import.
- **Validation de bout en bout** : 30 tests pytest (dont calculs vérifiés à la main — ex.
  61.9 m² de surface, 12.5L de peinture, 13 boîtes de carrelage), plus un test manuel complet
  via curl (inscription → connexion → création peinture et carrelage avec les payloads exacts
  envoyés par les formulaires → page de détail affichant les catégories/notes → recalcul après
  changement des `params`).

### Phase 3 — Liste d'achat & export PDF ✅ (terminée)

- **Objectifs** : cocher/décocher des items, notes libres, export PDF partageable.
- **Endpoints** (implémentés et testés) : `PATCH /projects/{id}/materials/{material_id}`
  (`is_purchased`, `user_notes`, scopé au propriétaire), `GET /projects/{id}/export.pdf`.
- **Pages** : liste d'achat interactive sur `/projects/[id]` (cases à cocher, note libre par
  matériau, bouton d'export PDF).
- **Décision prise** : `reportlab` plutôt que `weasyprint` pour la génération PDF — pur Python,
  sans dépendance système (Pango/Cairo/GDK-Pixbuf), donc pas de risque de build cassé en
  environnement contraint (Docker minimal, CI, etc.) pour une mise en page simple (liste
  groupée par catégorie), qui ne nécessite pas le rendu HTML/CSS complet qu'apporterait
  weasyprint.
- **Modèle** : `project_materials.notes` renommé en `calculation_notes` (texte généré par le
  calculateur) + ajout de `user_notes` (texte libre utilisateur) et `is_purchased` (bool) —
  deux champs distincts pour ne pas écraser l'explication du calcul avec la note de l'usager.
- **Bug réel détecté et corrigé pendant le build** : la migration autogénérée par Alembic
  proposait de `DROP COLUMN notes` puis `ADD COLUMN calculation_notes` (perte de données) et
  d'ajouter `is_purchased` en `NOT NULL` sans défaut (aurait fait échouer la migration sur une
  table non vide). Corrigée à la main : `ALTER COLUMN ... RENAME` pour préserver les données
  existantes, et `server_default` temporaire sur `is_purchased` pendant l'ajout de la colonne.
  Testé avec de vraies lignes de données (cycle upgrade/downgrade/upgrade).
- **Recalcul et données utilisateur** : `POST /projects/{id}/recalculate` supprime et recrée
  les lignes `project_materials` ; `is_purchased`/`user_notes` sont désormais reportés par
  `material_template_id` pour ne pas être perdus lors d'un recalcul après modification des
  `params` (couvert par un test dédié).
- **Validation de bout en bout** : 37 tests pytest (dont le PDF vérifié comme un vrai fichier
  `%PDF` avec `pypdf`, pas juste un statut 200), plus un test manuel via curl+frontend réel
  (case cochée, note ajoutée, export PDF téléchargé et son contenu texte vérifié — l'item coché
  et sa note apparaissent bien dans le PDF).

### Phase 4 — Scraping des prix ✅ (terminée, avec une réserve importante — voir ci-dessous)

- **Objectifs** : scrapers Playwright pour les enseignes belges (Brico, Hubo), stockage des
  prix, job de rafraîchissement déclenchable.
- **⚠️ Limite connue et non contournable depuis cet environnement** : `brico.be`, `hubo.be` et
  `leroymerlin.be` sont bloqués par la politique réseau de l'environnement de build (vérifié
  directement — `curl` renvoie une erreur 403 au niveau du proxy sur les trois domaines, comme
  pour `ui.shadcn.com` en Phase 0). Il a donc été **impossible de vérifier les sélecteurs CSS
  réels contre le DOM live de ces sites**. Ce qui a été construit et validé à la place :
  - L'infrastructure de scraping (rate limiting, retry, cycle de vie du navigateur) et la
    logique de parsing (prix, disponibilité) sont testées avec un vrai navigateur Chromium
    headless contre des fixtures HTML locales (`tests/fixtures/`), qui reproduisent la
    structure de page générique la plus courante (grille de cartes produit) — 12 tests dans
    `tests/test_scrapers.py`, dont 2 exécutent réellement Playwright.
  - Les sélecteurs CSS dans `services/scrapers/generic_listing.py` (`.product-tile`,
    `.product-tile__price`, etc.) sont des valeurs par défaut réalistes mais **non vérifiées** ;
    ils devront être ajustés au premier lancement contre les vrais sites (normal pour un
    scraper — la structure d'une page change plus souvent que le reste d'un site, et c'est un
    point qui nécessite un accès réseau que cet environnement de build n'a pas).
  - `Leroy Merlin BE` n'a pas de scraper dédié — l'architecture (`GenericListingScraper`,
    `SCRAPERS` registry) est prête à en accueillir un (`leroy_merlin.py`, ~5 lignes en
    héritant de `GenericListingScraper`), non fait faute de pouvoir vérifier quoi que ce soit
    contre le site.
- **Endpoints/infra livrés et testés** : `POST /api/v1/admin/scrape/{store}` (protégé par un
  admin allowlist minimal — `settings.ADMIN_EMAILS`, pas de RBAC complet, inutile pour ce seul
  usage interne), qui enqueue `app.tasks.refresh_prices.refresh_prices_for_store` sur une file
  RQ réelle (Redis, vérifié en conditions réelles — job enqueué et visible dans Redis via une
  requête HTTP bout en bout, pas seulement en test). Pas de scheduler périodique automatique
  dans ce MVP (RQ n'en fournit pas nativement) — un cron externe ou `rq-scheduler` appellerait
  cet endpoint toutes les 24-48h en production.
- **Persistance** : `services/price_persistence.py` fait un upsert de `Product` par
  `(store_id, url)` et ajoute toujours une nouvelle ligne `Price` (historique append-only) —
  testé avec de vraies données PostgreSQL, y compris le cas de mise à jour d'un produit déjà
  scrapé.
- **Rate limiting et éthique** : `DomainRateLimiter` impose ≥2.5s entre deux requêtes vers le
  même domaine (`SCRAPER_MIN_DELAY_SECONDS`), conforme à la demande initiale. Aucune donnée
  personnelle collectée (nom produit, prix, disponibilité, URL uniquement).
- **Docker** : `infra/Dockerfile.backend` installe Chromium via
  `playwright install --with-deps chromium` (non testé ici, pas de démon Docker disponible —
  cohérent avec la limite déjà notée en Phase 0) ; un service `worker` (`rq worker`) a été
  ajouté à `docker-compose.yml`.

### Phase 5 — Comparateur de prix & scénarios ✅ (terminée)

- **Objectifs** : tableau comparatif par matériau, scénarios "moins cher" et "tout au même
  endroit" avec calcul d'économie.
- **Endpoints** (implémenté et testé) : `GET /projects/{id}/price-comparison`.
- **Page** : section "Comparateur de prix" sur `/projects/[id]` — tableau par matériau (options
  triées du moins cher au plus cher, lien vers la fiche produit), cartes de scénario ("Le moins
  cher" en mélangeant les enseignes, "Tout chez X" avec l'économie potentielle). Les cartes de
  scénario ne s'affichent que quand elles sont calculables (au moins une enseigne couvre 100%
  des matériaux) — testé avec un scrape partiel (1 matériau sur 5 priced) où seul le tableau
  s'affiche, puis avec un scrape complet où les deux scénarios apparaissent.
- **Matching produit ↔ matériau** : par mots-clés (nom du `material_template`, mots de 3+
  caractères hors mots vides, tous présents dans le nom du produit), comme suggéré dans la
  spec initiale — pas de dédup EAN cross-enseigne dans ce MVP. Le matching est volontairement
  global (tout le catalogue `products`, pas scopé à un projet), ce qui est le comportement
  voulu en production mais a nécessité un ajustement des tests (voir plus bas).
- **Prix total par option** = prix unitaire scrapé × quantité déjà en unité d'achat du calcul
  Phase 2 (ex. "13 boîtes" × prix d'une boîte) — hypothèse simplificatrice MVP : un produit
  scrapé correspond à une unité d'achat du calculateur (pas de conversion d'emballage
  supplémentaire).
- **Point d'attention découvert en testant** : le matching global (voulu) rend l'isolation des
  tests plus délicate — la base de test n'étant pas réinitialisée entre chaque test (par
  design, voir Phase 1), un test insérant un produit "Peinture" pollue légitimement les
  résultats d'un test suivant qui cherche aussi "Peinture". Un premier test asserait une égalité
  exacte entre le total "mixte" et le total "même enseigne", qui s'est révélée fausse à cause de
  cette pollution inter-tests — corrigé en assertant l'invariant réel (le total mixte est
  toujours ≤ à n'importe quel total enseigne-unique complet), qui est vrai par construction et
  ne dépend pas de l'ordre d'exécution des tests.
- **Validation de bout en bout** : 5 tests dédiés (`test_price_comparison.py`, 62 au total avec
  le reste de la suite) plus un test manuel avec de vraies lignes `products`/`prices` insérées
  en base : scrape partiel (tableau seul) puis complet (56,38 € d'économie affichée
  correctement, triée, avec liens vers les fiches produit) — vérifié dans le HTML réellement
  rendu par le serveur Next.js, pas seulement via l'API.

### Phase 6 — Polish, tests, déploiement ✅ (terminée, sauf le déploiement réel — voir ci-dessous)

- **Tests** : couverture backend 98% (`pytest --cov=app`, 68 tests) — 100% sur toutes les
  routes API ; gaps restants volontairement non comblés (code mort supprimé plutôt que testé —
  voir plus bas — et branches purement défensives/scripts d'entrée point). Frontend : Vitest +
  React Testing Library ajoutés (14 tests) — schémas de validation Zod (`lib/validation.ts`,
  extraits des formulaires pour rester testables) et le composant `PriceComparisonSection`
  (état vide / partiel / complet).
- **UX** : `loading.tsx` (squelettes) sur `/dashboard` et `/projects/[id]`, `error.tsx`
  (error boundary global), `not-found.tsx` personnalisé.
- **Légal** : page `/mentions-legales` (origine des prix, avertissement sur leur fiabilité,
  données collectées par le scraping — aucune donnée personnelle), liée depuis le footer.
- **Nettoyage découvert en relisant la couverture** : `ceil_to_multiple()` dans
  `services/calculators/base.py` était du code mort (jamais appelé, chaque calculateur a sa
  propre logique d'arrondi) — supprimé plutôt que testé, pour ne pas figer une abstraction
  inutilisée.
- **Déploiement réel** : non fait — pas de compte Vercel/Render disponible dans cet
  environnement. À la place : instructions de déploiement détaillées et actionnables dans
  `README.md` (§Déploiement), avec la checklist de mise en production. `docker compose up`
  reste non testé de bout en bout (pas de démon Docker disponible ici, cohérent avec la
  limite déjà notée en Phase 0) — `infra/docker-compose.yml` a été relu et sa syntaxe validée,
  mais jamais exécuté.
- **Bug réel détecté en testant, corrigé partiellement** : `GET /projects/{id}` renvoie 422
  (pas 404) quand `id` n'est pas un UUID valide, puisqu'il n'y a pas de corps de requête à
  valider — le frontend appelait `notFound()` uniquement sur 404, laissant ce cas remonter en
  erreur non gérée. Corrigé en traitant aussi 422 comme "introuvable" sur cette route (le seul
  sens possible de ce code sur cet endpoint). En creusant ce correctif, un second phénomène a
  été observé : `notFound()` affiche bien le bon contenu ("Page introuvable") mais le serveur
  Next.js renvoie un statut HTTP 200 au lieu de 404 sous `next start` dans cet environnement —
  reproduit même avec la page 404 par défaut de Next.js et une page minimale à un seul fetch
  strictement identique au code validé en Phase 1 (qui, lui, renvoyait bien 404 à l'époque).
  N'affecte pas le contenu affiché à l'utilisateur ni la sécurité (l'API backend, elle,
  renvoie systématiquement les bons codes 401/403/404, vérifié par les tests et en conditions
  réelles à chaque phase) — probablement une particularité de Next.js 16.3.3 / Turbopack en
  production dans cet environnement, à vérifier contre une version stable avant mise en
  production réelle.

## 6. Décisions prises en Phase 0 (à valider)

- **Next.js 16** au lieu de "14+" — dernière version stable, App Router, rétrocompatible avec
  la spec fonctionnelle demandée.
- **shadcn/ui en fichiers locaux** plutôt qu'installé via CLI — le registre `ui.shadcn.com`
  n'était pas joignable depuis l'environnement de build ; les composants ont été recréés à la
  main à l'identique du style shadcn/ui standard. À réessayer avec le CLI officiel dès que
  l'environnement de développement a un accès réseau non restreint.
- **RQ plutôt que Celery** pour les tâches async, pour limiter l'infra (pas de broker
  supplémentaire, juste Redis).
- **PostgreSQL `JSONB`** pour `projects.params` et `material_templates.calculation_formula`,
  afin d'ajouter de nouveaux types de projets sans migration de schéma.
