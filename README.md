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

Tests et lint (couverture actuelle : 98%, `--cov-report=term-missing` pour le détail) :

```bash
python -m pytest
python -m pytest --cov=app --cov-report=term-missing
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

Tests, lint et build de production :

```bash
npm run test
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

## Déploiement

Architecture cible : **Vercel** pour le frontend, **Render** (ou Railway, équivalent) pour le
backend + PostgreSQL + Redis + worker RQ. Non testé de bout en bout dans cet environnement de
build (pas de démon Docker ni de compte Vercel/Render disponibles ici) — instructions à valider
au premier déploiement réel.

### Backend + PostgreSQL + Redis (Render)

1. Créer un service **PostgreSQL** managé sur Render — récupérer l'URL de connexion interne
   (`Internal Database URL`).
2. Créer un service **Redis** managé (ou Upstash) — récupérer son URL.
3. Créer un **Web Service** pointant sur ce repo, dossier `backend/` :
   - Build command : `pip install -r requirements.txt && playwright install chromium`
     (sans `--with-deps` : Render n'autorise pas `sudo` pendant le build sur un Web Service
     natif, `--with-deps` échoue avec une erreur d'authentification `su`. Sans les paquets
     système, Chromium devrait tout de même se lancer sur l'image de base Render — sinon,
     déployer le backend en tant que **Docker** Web Service en pointant sur
     `infra/Dockerfile.backend`, qui installe `--with-deps` normalement puisqu'un build Docker
     tourne déjà en root.)
   - Start command : `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - `backend/.python-version` fixe la version Python à 3.11 (celle utilisée pour tout le
     développement/tests) — sans ça, Render utilise sa version par défaut la plus récente, sur
     laquelle certaines dépendances (ex. `pydantic-core`) n'ont pas de wheel précompilée et
     échouent à la compilation. Si le build échoue quand même avec une erreur de compilation
     Rust/maturin, ajouter explicitement la variable d'environnement `PYTHON_VERSION=3.11.15`
     sur le service Render.
   - Variables d'environnement (voir `backend/.env.example`) : `DATABASE_URL` (l'URL Postgres
     de l'étape 1, avec le préfixe `postgresql+psycopg://`), `REDIS_URL`, `JWT_SECRET_KEY`
     (générer une valeur aléatoire, ex. `openssl rand -hex 32`), `FRONTEND_ORIGIN` (l'URL Vercel
     du frontend), `ADMIN_EMAILS`.
   - Après le premier déploiement (ou via le shell Render) : `alembic upgrade head && python -m app.db.seed`.
4. Créer un **Background Worker** sur le même repo/dossier avec la commande
   `rq worker --url $REDIS_URL`, mêmes variables d'environnement que le Web Service.
5. (Optionnel, pour rafraîchir les prix automatiquement) Créer un **Cron Job** Render appelant
   `POST /api/v1/admin/scrape/{store}` toutes les 24-48h pour chaque enseigne, avec un token
   admin — ou utiliser `rq-scheduler` dans le worker.

### Frontend (Vercel)

1. Importer ce repo sur Vercel, **Root Directory** = `frontend/`.
2. Variables d'environnement (voir `frontend/.env.example`) :
   - `NEXT_PUBLIC_API_URL` = l'URL du backend Render.
   - `AUTH_SECRET` = générer une valeur aléatoire (`npx auth secret` en local, puis copier).
   - `AUTH_TRUST_HOST=true` (nécessaire derrière le proxy Vercel).
3. Déployer — Vercel détecte Next.js automatiquement (build command par défaut).

### Checklist avant mise en production

- [ ] `JWT_SECRET_KEY` et `AUTH_SECRET` sont des valeurs aléatoires distinctes, pas celles des
      `.env.example`.
- [ ] `FRONTEND_ORIGIN` (backend) et `NEXT_PUBLIC_API_URL` (frontend) pointent l'un vers
      l'autre en HTTPS.
- [ ] `alembic upgrade head` et `python -m app.db.seed` ont été exécutés sur la base de prod.
- [ ] Le worker RQ tourne (sinon les scrapes déclenchés via `/admin/scrape` restent en attente
      indéfiniment).
- [ ] Les sélecteurs CSS des scrapers (`backend/app/services/scrapers/`) ont été vérifiés
      contre les sites réels et ajustés si besoin (voir `spec.md` §Phase 4 — non vérifiable
      depuis l'environnement où ce projet a été construit).

## Documentation associée

- [`spec.md`](./spec.md) — spécification fonctionnelle du MVP et plan des phases 0 à 6.
- [`CLAUDE.md`](./CLAUDE.md) — conventions de code et instructions pour les futures sessions
  de développement assisté.
