# Learn FastAPI — Tasks API

## Description du projet

API REST de gestion de tâches (todo list) construite avec **FastAPI**. Chaque utilisateur peut créer un compte, se connecter et gérer ses propres tâches. L'authentification est gérée par JWT (JSON Web Token) avec mots de passe hashés via bcrypt. Les données sont persistées dans une base **SQLite**.

## Stack technique

| Librairie | Version | Rôle |
|---|---|---|
| `fastapi` | 0.136.1 | Framework web |
| `uvicorn` | 0.47.0 | Serveur ASGI |
| `sqlalchemy` | 2.0.49 | ORM (accès base de données) |
| `pydantic` | (fourni par FastAPI) | Validation des schémas |
| `python-jose` | 3.5.0 | Encodage / décodage des JWT |
| `bcrypt` | 4.0.1 | Hashage des mots de passe |
| `python-dotenv` | 1.2.2 | Chargement des variables `.env` |
| `sqlite3` | (stdlib) | Base de données |

## Architecture du projet

```
learn fast api exo/
└── backend/
    ├── .env                       # Variables d'environnement (SECRET_KEY, etc.)
    ├── database.db                # Base SQLite (générée au lancement)
    └── app/
        ├── __init__.py
        ├── main.py                # Point d'entrée FastAPI, middleware CORS, montage des routers
        ├── database.py            # Engine SQLAlchemy, SessionLocal, get_db()
        ├── core/
        │   ├── __init__.py
        │   └── security.py        # Hash bcrypt, création/validation JWT, dépendance get_current_user
        ├── models/                # Modèles SQLAlchemy (tables)
        │   ├── __init__.py
        │   ├── user.py            # Table users
        │   └── task.py            # Table tasks
        ├── schemas/               # Schémas Pydantic (validation entrée/sortie)
        │   ├── __init__.py
        │   ├── user.py            # UserCreate, UserOut, UserLogin
        │   └── tasks.py           # TaskCreate, TaskOut
        └── routers/               # Endpoints regroupés par domaine
            ├── __init__.py
            ├── user.py            # /auth/register, /auth/login
            └── tasks.py           # CRUD /tasks
```

## Installation

### Prérequis
- Python 3.10+ (testé avec Python 3.14)

### Étapes

```powershell
# 1. Se placer dans le dossier backend
cd backend

# 2. Créer un environnement virtuel
python -m venv .venv

# 3. Activer l'environnement (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# 4. Installer les dépendances
pip install fastapi uvicorn sqlalchemy python-jose bcrypt python-dotenv

# 5. Créer le fichier .env (voir section suivante)

# 6. Lancer le serveur
uvicorn app.main:app --reload
```

L'API est ensuite disponible sur `http://127.0.0.1:8000` et la documentation Swagger sur `http://127.0.0.1:8000/docs`.

## Variables d'environnement

Fichier `backend/.env` :

| Variable | Description | Exemple |
|---|---|---|
| `SECRET_KEY` | Clé secrète utilisée pour signer les JWT | `d75721bb0b738d189b31322b17567901cd6270419a7dfdf1c06833659553a271` |
| `ALGORITHM` | Algorithme de signature JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée de validité du token (en minutes) | `300` |

Pour générer une nouvelle clé secrète :
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Middleware

### CORS (`fastapi.middleware.cors.CORSMiddleware`)

Configuré dans [backend/app/main.py](backend/app/main.py) pour autoriser un frontend en développement à appeler l'API depuis un autre port.

**Origines autorisées :**
- `http://localhost:5173` (Vite / React)
- `http://localhost:3000` (Create React App)

**Options :**
- `allow_credentials=True` — autorise l'envoi de cookies / headers d'authentification
- `allow_methods=["*"]` — toutes les méthodes HTTP (GET, POST, PUT, DELETE…)
- `allow_headers=["*"]` — tous les headers (dont `Authorization`)

> Pour la production, restreindre `allow_origins` au domaine réel du frontend et limiter `allow_methods` / `allow_headers` à ce qui est strictement nécessaire.

## Endpoints API

### Racine

| Méthode | Route | Auth | Description |
|---|---|---|---|
| `GET` | `/` | Non | Endpoint de test, renvoie `{"Hello": "World"}` |

### Authentification (`/auth`)

| Méthode | Route | Auth | Description |
|---|---|---|---|
| `POST` | `/auth/register` | Non | Crée un nouvel utilisateur. Body : `{ "name", "email", "password" }`. Retourne `UserOut`. |
| `POST` | `/auth/login` | Non | Authentifie un utilisateur (body JSON `{ "email", "password" }`) et renvoie `{ "access_token", "token_type": "bearer" }`. |

### Tâches (`/tasks`)

| Méthode | Route | Auth | Description |
|---|---|---|---|
| `POST` | `/tasks/` | **Oui** (Bearer) | Crée une tâche liée à l'utilisateur connecté. Body : `TaskCreate`. |
| `GET` | `/tasks/` | **Oui** (Bearer) | Liste toutes les tâches de l'utilisateur connecté. |
| `PUT` | `/tasks/{task_id}` | **Oui** (Bearer) | Met à jour les champs `title`, `description`, `done` d'une tâche existante. |

L'authentification utilise le schéma `HTTPBearer` : envoyer `Authorization: Bearer <token>` dans les headers (ou via le bouton **Authorize** de Swagger).

## Modèles de données

### Table `users` ([backend/app/models/user.py](backend/app/models/user.py))

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `Integer` | Clé primaire, indexée |
| `name` | `String` | — |
| `email` | `String` | Unique, indexée |
| `hashed_password` | `String` | — |

### Table `tasks` ([backend/app/models/task.py](backend/app/models/task.py))

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | `Integer` | Clé primaire, indexée |
| `user_id` | `Integer` | Clé étrangère → `users.id`, `NOT NULL` |
| `title` | `String` | — |
| `description` | `String` | Nullable |
| `done` | `Boolean` | Défaut : `False` |

### Schémas Pydantic

- **`UserCreate`** : `name: str`, `email: str`, `password: str`
- **`UserOut`** : `id: int`, `name: str`, `email: str`
- **`UserLogin`** : `email: str`, `password: str`
- **`TaskCreate`** : `title: str`, `description: str | None`, `done: bool = False`
- **`TaskOut`** : hérite de `TaskCreate` + `id: int`

## Points d'amélioration

Bugs et limitations observés dans le code actuel :

1. **Faille de sécurité dans `PUT /tasks/{task_id}`** — la route ne vérifie pas que la tâche appartient à `current_user`. **N'importe quel utilisateur authentifié peut modifier les tâches d'un autre utilisateur** en devinant un `task_id`. Il faut ajouter un filtre `Task.user_id == current_user.id`.

2. **Pas de route `DELETE /tasks/{task_id}`** — le CRUD est incomplet.

3. **Pas de `requirements.txt` ni `pyproject.toml`** — les versions des dépendances ne sont pas figées, l'installation n'est pas reproductible. Faire `pip freeze > requirements.txt`.

4. **Pas de gestion d'erreur sur email déjà existant** dans `/auth/register` — une seconde inscription avec le même email lèvera une `IntegrityError` (500) au lieu d'un 400 propre.

5. **Validation email faible** — `email: str` au lieu de `EmailStr` (Pydantic). Aucune validation du format.

6. **`Base.metadata.create_all` au démarrage** — pas de système de migration (Alembic). Toute modification d'un modèle après création de la DB échoue silencieusement (rencontré pendant le dev avec `user_id`).

7. **Pas de schéma `TaskUpdate` dédié** — `PUT /tasks/{task_id}` utilise `TaskCreate`, forçant le client à renvoyer tous les champs même pour une mise à jour partielle.

8. **`echo=True` sur l'engine SQLAlchemy** ([backend/app/database.py](backend/app/database.py)) — pollue les logs en production, à mettre à `False` ou conditionner via variable d'env.

9. **Convention de nommage** — `Task_create` dans [backend/app/routers/tasks.py](backend/app/routers/tasks.py) ne respecte pas le `snake_case` PEP 8 (devrait être `task_create`).

10. **Pas de pagination sur `GET /tasks/`** — renvoie toute la liste, pas viable pour des volumes importants.

11. **Deux fichiers `database.db` possibles** (`backend/database.db` et `backend/app/database.db`) selon le dossier depuis lequel uvicorn est lancé (chemin relatif `./database.db`). Utiliser un chemin absolu ou une variable d'env.

12. **`response_model` manquant sur `GET /tasks/`** — la sortie n'est ni documentée dans Swagger ni filtrée par un schéma Pydantic.
