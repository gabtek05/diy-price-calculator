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
- `npm run lint` et `npm run build` doivent passer avant de considérer une tâche terminée.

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
- Plan détaillé des phases de développement : `spec.md`.
