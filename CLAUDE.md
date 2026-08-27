# CLAUDE.md

Instructions pour toute session de développement (assistée ou non) sur ce repo.

## Le produit

DIY Price Calculator : calcule les matériaux nécessaires à un projet de bricolage, génère une
liste d'achat, et (à partir de la Phase 4) compare les prix entre enseignes. Voir `spec.md`
pour le détail fonctionnel et `README.md` pour le setup.

## Stack et conventions

**Backend (`backend/`)**

- Python 3.11+, type hints partout (`from __future__ import annotations` dans les modèles
  pour permettre les références directes non-quotées).
- FastAPI + Pydantic v2 pour les schémas de requêtes/réponses (jamais les modèles SQLAlchemy
  directement dans les réponses API).
- SQLAlchemy 2 style déclaratif (`Mapped[...]`, `mapped_column`), pas l'ancien style `Column`.
- Un module par enseigne dans `services/scrapers/`, une fonction pure par type de calcul dans
  `services/calculators/`.
- Migrations : ne jamais modifier `app/db/models/*` sans régénérer une migration Alembic
  (`alembic revision --autogenerate -m "..."`) et vérifier le diff généré à la main — les
  types `Enum` PostgreSQL partagés entre tables ne sont pas droppés automatiquement par
  autogenerate en downgrade, il faut l'ajouter manuellement (voir la migration initiale pour
  l'exemple).
- Formatage/lint : `ruff check app tests` doit passer sans erreur avant de considérer une
  tâche terminée.

**Frontend (`frontend/`)**

- TypeScript strict, App Router (pas de `pages/`).
- Composants shadcn/ui dans `components/ui/` — ce sont des fichiers copiés localement (pas un
  package npm), donc on les édite directement si besoin. Le CLI `shadcn@latest` peut être
  indisponible selon l'environnement réseau ; dans ce cas, ajouter un composant à la main en
  suivant le style des fichiers existants (`cva` pour les variants, `cn()` pour merge de
  classes, `data-slot` sur l'élément racine).
- `lib/api.ts` est le seul point d'appel vers le backend — ne pas fetch directement dans les
  composants.
- `npm run lint`, `npm run build` et `npm run test` (Vitest + React Testing Library) doivent
  passer avant de considérer une tâche terminée. Les schémas Zod de validation vivent dans
  `lib/validation.ts` (pas inline dans les composants de formulaire) pour rester testables
  indépendamment du rendu.

## Règles générales

- Avant de coder une fonctionnalité non triviale, résumer ce qui va être fait, les fichiers
  touchés, et les risques, avant d'écrire le code.
- Ne pas ajouter d'abstraction, de fallback ou de gestion d'erreur pour des cas qui ne peuvent
  pas se produire. Pas de code mort, pas de flags de compatibilité "au cas où".
- Toute nouvelle fonctionnalité backend avec effet observable (endpoint, calcul) doit avoir un
  test qui la couvre. Toute modification de schéma DB doit avoir une migration testée
  (`alembic upgrade head` puis `alembic downgrade base` puis `alembic upgrade head` sans
  erreur).
- Mettre à jour `README.md` si l'installation, les variables d'environnement, ou les
  commandes de lancement changent. Mettre à jour `spec.md` si le périmètre fonctionnel change.
- Ne jamais committer de secret réel (`.env`, clés API) — seuls les `.env.example` sont versionnés.
- Aucun scraping de données personnelles : uniquement nom produit, prix, disponibilité, URL
  publique. Respecter un rate limit d'au moins 1 requête / 2-3 secondes par domaine scrapé.

## Où trouver quoi

- Schéma de base de données : `backend/app/db/models/`.
- Migration initiale (référence pour le style des futures migrations) :
  `backend/alembic/versions/`.
- Catalogue de matériaux (seed idempotent) : `backend/app/db/seed.py` — les noms doivent
  rester synchronisés avec les `MaterialLine.template_name` produits par
  `backend/app/services/calculators/*.py`.
- Scrapers : `backend/app/services/scrapers/generic_listing.py` porte la logique de parsing
  partagée (sélecteurs CSS surchargeables) ; `brico.py`/`hubo.py` n'y ajoutent que l'URL de
  base. Testés contre des fixtures HTML locales (`backend/tests/fixtures/`), pas contre les
  sites réels (bloqués par la politique réseau de l'environnement de build — voir `spec.md`
  §Phase 4). Un nouveau scraper = une nouvelle classe héritant de `GenericListingScraper` +
  une entrée dans `SCRAPERS` (`services/scrapers/__init__.py`).
- Plan détaillé des phases de développement : `spec.md`.

## Ajouter un nouveau type de projet (parquet, isolation, placo)

1. Ajouter le schéma de params dans `backend/app/schemas/calculators.py`.
2. Écrire `backend/app/services/calculators/<type>.py` avec une fonction `calculate(params) ->
   list[MaterialLine]` pure (testable sans DB).
3. Enregistrer le type dans `_CALCULATORS` (`backend/app/services/calculators/__init__.py`).
4. Ajouter les lignes correspondantes dans `MATERIAL_TEMPLATES`
   (`backend/app/db/seed.py`) — les `name` doivent correspondre exactement aux
   `MaterialLine.template_name` du calculateur.
5. Créer le formulaire wizard frontend (`frontend/app/projects/new/<type>-form.tsx`) et
   l'ajouter à la liste `available: true` dans `new-project-form.tsx`.
6. Aucune migration Alembic n'est nécessaire : `projects.params` et
   `material_templates.calculation_formula` sont en JSONB.
