# Level Arena

Jeu multijoueur en ligne en temps réel, en architecture client-serveur : plusieurs joueurs rejoignent la même partie, affrontent des monstres pilotés par le serveur et voient l'état du jeu se mettre à jour en direct.

> **EN** — Real-time online multiplayer game (client-server). Python backend with FastAPI, Socket.IO and PostgreSQL, deployed with Docker on a Linux server. Desktop client built with Pygame.

## Fonctionnalités

- Comptes joueurs : inscription et connexion avec mot de passe haché (bcrypt) et token de session
- Liste des parties publiques mise à jour en temps réel, salle d'attente, configuration de partie
- Parties multijoueurs : déplacements, attaques, points de vie, monstres qui agissent seuls côté serveur
- Chat pendant la partie
- Éditeur de cartes (cartes décrites en texte : `#` mur, `.` sol, `M` zone d'apparition de monstre)
- Sauvegarde et reprise des parties, score des joueurs

## Architecture

```
Client Pygame ──── REST (requests) ────▶ FastAPI ── SQLAlchemy ──▶ PostgreSQL
      ▲                                     │
      └──────── Socket.IO (temps réel) ◀────┘
                                   GameServer : état des parties en mémoire
```

- **Serveur de jeu en mémoire** (`backend/app/core/game_server.py`) : source de vérité pendant qu'une partie tourne (parties actives, sessions, monstres).
- **Temps réel** (`backend/app/realtime/socket_server.py`) : une room Socket.IO par partie (`match:<id>`) ; l'état de la partie est diffusé à tous ses joueurs.
- **Boucle de fond asyncio** (`backend/app/main.py`) : toutes les 1,5 s, elle fait agir les monstres, diffuse le nouvel état et enregistre en base les parties terminées.
- **API REST** découpée par domaine : `auth`, `match`, `map`, `monster`, `admin`.
- **Persistance** : PostgreSQL via SQLAlchemy 2 (comptes, sessions, cartes, parties, scores).
- **Client** (`frontend/`) : Pygame, organisé en vues / contrôleurs / services (client REST + client temps réel), sprites animés, 1280×720 à 60 FPS.

## Défi principal : la synchronisation

Tous les joueurs doivent voir la même partie au même moment, alors que chacun agit de son côté. Le serveur est la seule source de vérité : les clients envoient leurs actions, le serveur met à jour l'état en mémoire puis le renvoie à toute la room de la partie. Les monstres sont calculés uniquement côté serveur, au rythme de la boucle de fond, pour que tous les clients les voient au même endroit.

## Stack

| Partie | Technologies |
|---|---|
| Backend | Python 3.12, FastAPI, python-socketio, SQLAlchemy 2, psycopg 3, bcrypt |
| Client | Pygame, requests, python-socketio |
| Base de données | PostgreSQL 16 |
| Déploiement | Docker, docker-compose, serveur Linux (limites mémoire pour tenir sur 512 Mo de RAM) |
| Tests | pytest, httpx (tests par domaine et scénarios de bout en bout) |

## Lancer le projet

### Backend (Docker)

```bash
cp .env.example .env          # puis choisir un mot de passe pour POSTGRES_PASSWORD
docker compose up -d --build
```

L'API écoute sur http://localhost (port 80, redirigé vers le port 8000 du conteneur).
Pour créer une carte et des types de monstres de démonstration :

```bash
curl -X POST http://localhost/seed_demo_data
```

### Client

```bash
pip install -r frontend/requirements.txt
python -m frontend.main
```

L'adresse du serveur se règle dans `frontend/config.py` (`API_BASE_URL`).

### Tests

```bash
pip install -r backend/requirements-dev.txt
pytest backend/tests
```

Attention : les tests vident les tables. Lance-les sur une base dédiée (`DATABASE_URL` dans `.env`).

## Structure

```
backend/
  app/
    core/       serveur de jeu en mémoire
    realtime/   Socket.IO
    routers/    API REST par domaine
    db/         modèles SQLAlchemy et accès aux données
    models/     objets de jeu (partie, joueur, monstre, carte)
    schemas/    validation des requêtes
  tests/
frontend/
  views/  controllers/  services/  rendering/  ui/
docker-compose.yml
```

## Développement

Développé seul, de décembre 2025 à septembre 2026, avec Claude Code comme assistant IA (certains commits sont co-signés).

## Crédits

Graphismes : *16x16 DungeonTileset II*, par 0x72.
