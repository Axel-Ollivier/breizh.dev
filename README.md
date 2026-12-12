# breizh.dev

Portail développeur — .NET 8 Blazor Web App avec MudBlazor.

## Stack

- **.NET 8** — Blazor Web App (Server-side rendering + îlots interactifs)
- **MudBlazor** — Composants UI avec thème custom (light/dark)
- **Docker** — Conteneurisation et déploiement

## Prérequis

- [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
- [Docker](https://docs.docker.com/get-docker/) (optionnel, pour le build conteneurisé)

## Lancer le projet

```bash
# Restaurer les dépendances
dotnet restore src/BreizhDev/BreizhDev.csproj

# Lancer en mode développement
dotnet run --project src/BreizhDev
```

L'application sera accessible sur `https://localhost:7210` (ou `http://localhost:5210`).

## Build de production

```bash
dotnet publish src/BreizhDev -c Release -o ./publish
```

## Docker

### Build local

```bash
docker build -t breizhdev .
```

### Lancer le conteneur

```bash
docker run -d --name breizhdev -p 8080:8080 breizhdev
```

L'application sera accessible sur `http://localhost:8080`.

## Structure

```
src/BreizhDev/
├── Components/
│   ├── Layout/          → MainLayout
│   ├── Shared/          → HeroSection, ProjectCard, TagBadge, ThemeToggle
│   └── Pages/           → Home, Projects, ProjectDetail, About
├── Content/
│   └── projects/        → projects.json
├── Models/              → Project
├── Services/            → ContentService
├── Theme/               → Thème MudBlazor custom
└── wwwroot/css/         → Styles globaux
```

## Contenu

### Projets

Les projets sont définis dans `Content/projects/projects.json` :

```json
[
  {
    "slug": "mon-projet",
    "title": "Mon projet",
    "description": "Description courte.",
    "tags": ["Blazor", ".NET"],
    "gitHubUrl": "https://github.com/user/repo",
    "demoUrl": "https://demo.example.com",
    "imageUrl": null
  }
]
```

## Mini apps (sous-domaines)

[Bingo multijoueur](apps/bingo/README.md) est disponible sous `/bingo/` sur le
domaine existant, avec Vue 3, ASP.NET Core 10 et SignalR. Ses deux conteneurs
sont construits et déployés par la même CI, sans modification DNS.

[Krampouezh](apps/krampouezh/README.md) propose un top 100 partagé et le rang de
chaque score parmi toutes les parties enregistrées, avec ASP.NET Core 10 et SQLite.

En plus du site principal, le dépôt héberge des **mini apps** autonomes,
chacune servie sur son propre sous-domaine via un conteneur dédié. Le routage est
géré par **Traefik** (labels Docker dans `docker-compose.prod.yml`).

```
apps/
├── prout/               → prout.breizh.dev (page statique, servie par nginx)
│   ├── index.html
│   └── Dockerfile
├── krampouezh/          → krampouezh.breizh.dev (jeu canvas et classement partagé)
│   ├── index.html
│   ├── server/          → API ASP.NET Core 10, scores persistés avec SQLite
│   └── Dockerfile
├── awen/                → awen.breizh.dev (séquenceur hardstyle génératif — Vite + React + Tone.js)
│   ├── src/             → engine (logique pure) / audio (Tone) / ui (React) / state (Zustand)
│   └── Dockerfile       → build Vite puis nginx statique
├── riboul/              → riboul.breizh.dev (jeu d'apéro façon Picolo, page statique)
│   ├── index.html
│   └── Dockerfile
└── idle-consulting/     → idle.breizh.dev (ESN Idle, jeu incrémental de consulting — Vite + React)
    ├── src/             → components / game / hooks / utils
    └── Dockerfile       → build Vite puis nginx statique
```

### Ajouter une app

Les nouvelles apps ont leur propre dépôt et leur propre build d’image Docker.
La cible de déploiement (VPS, domaine, Compose) se déclare dans le dépôt Infra.
Les dossiers sous `apps/` restent la source historique des mini-apps : leur
présence ici ne déclenche plus de build ni de déploiement dédié.

## Déploiement

**Build Breizh.dev portal** vérifie le Dockerfile racine sur les pull requests
et publie une image du portail par commit sur les branches éligibles. Ce dépôt
ne lance aucun déploiement ; le workflow manuel **Deploy project** est dans
Infra. Voir le [guide de transition](docs/portal-ci-migration.md) pour les
branches éligibles et l’ordre de bascule.

## Licence

Voir [LICENSE](LICENSE).
