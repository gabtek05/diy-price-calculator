# DIY Price Calculator

SaaS B2C qui aide les particuliers à estimer les matériaux et le budget de leurs travaux de
bricolage (peinture, carrelage, parquet, isolation, placo), puis à comparer les prix chez
plusieurs enseignes de bricolage avant d'acheter.

Marché initial : Belgique (EUR), en français. Conçu pour être étendu à d'autres pays/langues.

**État actuel : Phases 0 à 5 terminées** (setup, auth/CRUD projets, calculateurs peinture et
carrelage, liste d'achat interactive + export PDF, scraping de prix, comparateur de prix &
scénarios). Voir [`spec.md`](./spec.md) pour le détail des fonctionnalités et le plan de la
phase 6 (polish/déploiement).

> ⚠️ Les sites de Brico/Hubo sont bloqués par la politique réseau de l'environnement où ce
> projet a été construit — les sélecteurs CSS des scrapers (`backend/app/services/scrapers/`)
> n'ont donc **pas pu être vérifiés contre le DOM réel** de ces sites, seulement contre des
> fixtures HTML locales. À ajuster au premier lancement réel. Voir `spec.md` §Phase 4 pour le
> détail.

## Stack technique

| Domaine       | Choix                                                              |
| ------------- | ------------------------------------------------------------------- |
| Frontend      | Next.js 16 (App Router), TypeScript, Tailwind CSS v4, shadcn/ui     |
| Auth          | NextAuth.js (Auth.js v5) — provider Credentials (email + mot de passe) relayant un JWT backend |
| État serveur  | TanStack Query                                                      |
| Formulaires   | React Hook Form + Zod                                               |
| Backend       | Python 3.11, FastAPI, Pydantic v2                                   |
| Base de données | PostgreSQL, SQLAlchemy 2 (ORM), Alembic (migrations)               |
| Tâches async  | Redis + RQ (scraping, rafraîchissement des prix)                    |
| Scraping      | Playwright (async)                                                  |
| Export PDF    | reportlab (pur Python, sans dépendance système)                     |
| Infra         | Docker / docker-compose pour le dev local                           |

> Next.js 16 a été utilisé plutôt que la version "14+" demandée initialement : c'est la
> dernière version stable de Next.js au moment du build, toujours sur l'App Router, donc
> pleinement compatible avec la spec. À signaler si une version précise est requise pour des
> raisons de compatibilité avec un hébergeur.

## Structure du repo

```
diy-price-calculator/
├── frontend/                  Next.js App Router (TS + Tailwind + shadcn/ui)
│   ├── app/                   Routes : /, /auth/login, /auth/signup, /dashboard,
│   │                          /projects/new, /projects/[id], /profile
│   ├── components/ui/         Composants shadcn/ui (Button, Input, Label, Card...)
│   ├── lib/                   utils.ts (cn), api.ts (fetch wrapper backend)
│   └── types/                 Types partagés avec les schémas Pydantic du backend
├── backend/                   API FastAPI
│   ├── app/
│   │   ├── core/               config.py (Settings via env), security.py (JWT, hash)
│   │   ├── db/                 models/ (SQLAlchemy), session.py, base.py
│   │   ├── schemas/             Schémas Pydantic (requêtes/réponses API)
│   │   ├── api/                 routes/ (endpoints), router.py, deps.py
│   │   ├── services/
│   │   │   ├── calculators/      Logique de calcul de matériaux par type de projet
│   │   │   ├── scrapers/         Un module par enseigne (Brico, Hubo, Leroy Merlin...)
│   │   │   └── price_comparison/ Scénarios "moins cher" / "même enseigne"
│   │   └── tasks/                Jobs asynchrones (rafraîchissement des prix)
│   ├── alembic/                 Migrations de schéma
│   └── tests/                    Tests pytest
└── infra/
    ├── docker-compose.yml       Postgres + Redis + backend + frontend
    ├── Dockerfile.backend
    └── Dockerfile.frontend
```

## Installation locale

### Prérequis

- Node.js 22+, npm
- Python 3.11+
- PostgreSQL 16 (local ou via Docker)
- Redis (pour les tâches async, à partir de la Phase 4)

### Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # requirements.txt + outils de dev (pytest, ruff, mypy)

cp .env.example .env
# éditer .env : DATABASE_URL, JWT_SECRET_KEY, ...

# Base de données (Postgres doit tourner et le rôle/DB de .env doivent exister)
alembic upgrade head
python -m app.db.seed   # catalogue de matériaux + enseignes (idempotent) — requis pour créer un projet

# Navigateur pour les scrapers (app/services/scrapers/) - une seule fois
playwright install chromium

uvicorn app.main:app --reload
# → http://localhost:8000  (docs interactives : http://localhost:8000/docs)
```

Pour tester le scraping/la file de tâches en local, Redis doit tourner (`redis-server`), et un
worker doit être lancé pour consommer les jobs :

```bash
rq worker --url redis://localhost:6379/0
```

Déclencher un scrape à la demande (utilisateur admin — voir `ADMIN_EMAILS` dans `.env`) :

```bash
curl -X POST http://localhost:8000/api/v1/admin/scrape/brico -H "Authorization: Bearer <token>"
```

Tests et lint :

```bash
python -m pytest
ruff check app tests
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
# éditer .env.local : NEXT_PUBLIC_API_URL vers l'API backend

npm run dev
# → http://localhost:3000
```

Lint et build de production :

```bash
npm run lint
npm run build
```

### Avec Docker Compose (backend + DB + Redis + frontend)

```bash
cd infra
docker compose up --build
```

> Non testé en conditions réelles dans cet environnement (le démon Docker n'y est pas
> disponible) — la configuration a été validée syntaxiquement (YAML) et par lecture, mais
> à vérifier lors du premier lancement local.

## Variables d'environnement

Voir `backend/.env.example` et `frontend/.env.example` pour la liste complète. Points clés :

- `DATABASE_URL` (backend) : connexion PostgreSQL, format `postgresql+psycopg://user:pass@host:port/db`.
- `JWT_SECRET_KEY` (backend) : secret pour signer les tokens — à générer aléatoirement en prod.
- `NEXT_PUBLIC_API_URL` (frontend) : URL publique de l'API backend.
- `AUTH_SECRET` (frontend) : secret NextAuth pour signer les sessions — à générer aléatoirement
  en prod (`npx auth secret` ou équivalent). `EMAIL_SERVER`/`AUTH_GOOGLE_ID` etc. sont
  documentés pour une évolution future vers magic link / Google OAuth mais ne sont pas utilisés
  par le provider Credentials actuel.

## Déploiement (cible)

- **Frontend** : Vercel (déploiement natif Next.js).
- **Backend + DB + scraping** : Render ou Railway (API FastAPI + PostgreSQL managé + worker
  RQ/Celery pour le scraping), ou un VPS/Cloud Run si un contrôle plus fin est nécessaire pour
  Playwright (empreinte mémoire, navigateurs headless).
- Instructions détaillées de déploiement à écrire en Phase 6, une fois l'architecture stabilisée.

## Documentation associée

- [`spec.md`](./spec.md) — spécification fonctionnelle du MVP et plan des phases 0 à 6.
- [`CLAUDE.md`](./CLAUDE.md) — conventions de code et instructions pour les futures sessions
  de développement assisté.
