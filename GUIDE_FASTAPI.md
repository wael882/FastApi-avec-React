# Guide — Créer un backend FastAPI de zéro

Mémo personnel pour démarrer n'importe quel projet avec un backend FastAPI + SQLAlchemy + Auth JWT.

---

## Partie 1 — Setup du projet

### 1.1 Structure recommandée

```
mon_projet/
└── backend/
    ├── .venv/                  # environnement virtuel Python
    └── app/
        ├── __init__.py
        ├── main.py             # point d'entrée FastAPI
        ├── database.py         # connexion SQLAlchemy
        ├── core/               # config, sécurité, JWT
        │   ├── __init__.py
        │   └── security.py
        ├── routers/            # routes regroupées par ressource
        │   ├── __init__.py
        │   └── <ressource>.py
        ├── schemas/            # schémas Pydantic (validation des données)
        │   ├── __init__.py
        │   └── <ressource>.py
        └── models/             # modèles SQLAlchemy (tables)
            ├── __init__.py
            └── <ressource>.py
```

### 1.2 Environnement virtuel

Dans le dossier `backend/` :

```bash
python -m venv .venv               # création
.venv\Scripts\activate             # activation (Windows)
# source .venv/bin/activate        # activation (Linux/Mac)
deactivate                         # pour sortir
```

### 1.3 Installation des dépendances

```bash
python -m pip install --upgrade pip
pip install "fastapi[standard]"
pip install "uvicorn[standard]"
pip install sqlalchemy
```

Pour sauvegarder/restaurer :

```bash
pip freeze > requirements.txt          # exporter
pip install -r requirements.txt        # réinstaller
```

### 1.4 Lancer le serveur

Depuis `backend/` :

```bash
uvicorn app.main:app --reload
```

- `app.main` = chemin du module Python
- `app` = l'objet `FastAPI()`
- `--reload` = redémarre auto à chaque modif (dev)

Docs auto : http://127.0.0.1:8000/docs

---

## Partie 2 — Architecture FastAPI

### 2.1 Point d'entrée — `app/main.py`

```python
from fastapi import FastAPI
from app.routers import <ressource>

app = FastAPI()
app.include_router(<ressource>.router)

@app.get("/")
def read_root():
    return {"Hello": "World"}
```

### 2.2 Schémas Pydantic — `app/schemas/<ressource>.py`

Les schémas valident et parsent les données entrantes/sortantes.

```python
from pydantic import BaseModel

class ItemCreate(BaseModel):
    titre: str
    description: str | None = None
    done: bool = False

class ItemOut(ItemCreate):
    id: int
```

- `ItemCreate` : ce que le client envoie (POST/PUT).
- `ItemOut` : ce que l'API renvoie (avec `id`, etc.).

### 2.3 Routes — `app/routers/<ressource>.py`

```python
from fastapi import APIRouter
from app.schemas.<ressource> import ItemCreate, ItemOut

router = APIRouter(prefix="/items", tags=["items"])

@router.get("/")
def list_items():
    ...

@router.post("/")
def create_item(item: ItemCreate):
    ...

@router.get("/{item_id}")
def get_item(item_id: int):
    ...

@router.delete("/{item_id}")
def delete_item(item_id: int):
    ...
```

- `prefix` : préfixe commun aux routes du module.
- `tags` : regroupe les routes dans la doc Swagger.

**Règle sur l'ordre des arguments :** les paramètres **sans défaut** (path, body) d'abord, puis les **avec défaut** (`Depends(...)`).

### 2.4 Middleware CORS

**À quoi ça sert :** par défaut, un navigateur **bloque** les requêtes JS faites depuis un domaine/port différent de celui de l'API (politique *Same-Origin*). Exemple : ton frontend tourne sur `http://localhost:5173` (Vite) et appelle l'API sur `http://localhost:8000` → bloqué sans CORS.

Le middleware **CORS** ajoute les bons headers `Access-Control-Allow-*` dans les réponses pour autoriser explicitement certaines origines.

**Dans `app/main.py`** :

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
    "http://localhost:5173",  # Vite (React/Vue)
    "http://localhost:3000",  # Create React App / Next.js
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # domaines autorisés
    allow_credentials=True,       # autorise cookies / header Authorization
    allow_methods=["*"],          # GET, POST, PUT, DELETE, ...
    allow_headers=["*"],          # tous les headers (dont Authorization)
)
```

**Points importants :**

- `add_middleware` doit être appelé **avant** `include_router` (l'ordre des middlewares compte).
- `allow_credentials=True` + `allow_origins=["*"]` est **interdit** par la spec CORS → il faut lister les origines explicitement si tu veux les credentials.
- En **prod** : remplacer `["*"]` par la liste réelle des méthodes/headers utilisés, et mettre l'URL réelle du frontend dans `origins`.
- Le navigateur envoie d'abord une requête **`OPTIONS` (preflight)** pour vérifier que l'origine est autorisée, puis la vraie requête. Pas besoin de coder la route `OPTIONS`, le middleware s'en occupe.

---

## Partie 3 — Base de données

### 3.1 Connexion — `app/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite+pysqlite:///./database.db", echo=True)
Base = declarative_base()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**À retenir :**

- `create_engine` : connexion à la DB (ici SQLite local).
- `Base` : classe parente de tous les modèles.
- `sessionmaker` : fabrique des sessions, gérée par un **pool** (connexions préparées à l'avance, empruntées puis libérées).
- `get_db` : dépendance FastAPI qui ouvre une session, la fournit via `yield`, puis la ferme (même en cas d'erreur).

### 3.2 Modèles SQLAlchemy — `app/models/<ressource>.py`

```python
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String, nullable=True)
    done = Column(Boolean, default=False)
```

### 3.3 Créer les tables au démarrage

Dans `app/main.py` :

```python
from app.database import Base, engine
from app.models import <ressource>   # import obligatoire pour enregistrer la table

Base.metadata.create_all(bind=engine)
```

> En prod : utiliser **Alembic** pour gérer les migrations.

### 3.4 Utiliser la DB dans un endpoint

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.item import Item

@router.get("/")
def list_items(db: Session = Depends(get_db)):
    return db.query(Item).all()
```

### 3.5 Opérations CRUD de base

**Lire**

```python
db.query(Item).all()                              # tous
db.query(Item).filter(Item.id == id).first()      # un par id
```

**Écrire**

```python
db.add(obj)        # prépare l'insertion
db.commit()        # sauvegarde
db.refresh(obj)    # recharge depuis la DB (récupère id auto, etc.)
```

**Supprimer**

```python
db.delete(obj)
db.commit()
```

Couvre 90% des cas. Le reste (jointures, transactions) à voir au besoin.

---

## Partie 4 — Authentification (JWT + OAuth2)

### 4.1 Concepts

- **JWT (JSON Web Token)** : un jeton signé contenant des infos (ex: l'id utilisateur) + une date d'expiration. Le client le renvoie à chaque requête pour prouver son identité.
- **`python-jose[cryptography]`** : crée et décode les tokens JWT.
- **`passlib[bcrypt]`** : hash les mots de passe. **On ne stocke jamais un mot de passe en clair** — bcrypt le transforme en chaîne illisible et permet de vérifier un mot de passe sans pouvoir le récupérer.
- **OAuth2 Password flow** : standard pour login email/password → token. FastAPI fournit `OAuth2PasswordBearer` et `OAuth2PasswordRequestForm`.

### 4.2 Installation

```bash
pip install "passlib[bcrypt]"
pip install "python-jose[cryptography]"
pip install python-multipart      # parsing du form-data (obligatoire pour OAuth2)
```

### 4.3 Modèle User — `app/models/user.py`

```python
from sqlalchemy import Column, Integer, String
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
```

> Toujours `hashed_password`, jamais `password`.

### 4.4 Schémas — `app/schemas/user.py`

```python
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True   # permet de retourner un objet SQLAlchemy

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
```

### 4.5 Sécurité — `app/core/security.py`

```python
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext

SECRET_KEY = "à-remplacer-par-une-vraie-clé-secrète"   # via variable d'env en prod
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None
```

### 4.6 Routes auth — `app/routers/auth.py`

```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, Token
from app.core.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    new_user = User(email=user.email, hashed_password=hash_password(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants invalides",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": str(user.id)})
    return Token(access_token=token)
```

> `OAuth2PasswordRequestForm` impose les champs `username` (on y met l'email) et `password`, envoyés en **form-data** (pas JSON).

### 4.7 Dépendance — récupérer l'utilisateur courant

Dans `app/core/security.py` :

```python
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_token(token)
    if payload is None or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Token invalide")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")
    return user
```

### 4.8 Protéger une route

```python
from app.core.security import get_current_user
from app.models.user import User

@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
```

Toute route avec `Depends(get_current_user)` est protégée : sans token valide → 401.

### 4.9 Tester dans Swagger

1. `POST /auth/register` → créer un compte.
2. `POST /auth/login` → récupérer le `access_token`.
3. Cliquer sur **Authorize** (cadenas en haut à droite de Swagger), coller le token.
4. Les routes protégées sont maintenant accessibles.

---

## Partie 5 — Ordre de création d'une ressource

1. **Schéma** Pydantic (`schemas/`) — forme des données.
2. **Modèle** SQLAlchemy (`models/`) — table en DB.
3. **Router** (`routers/`) — endpoints utilisant schémas + modèles + DB.
4. **Inclure le router** dans `main.py`.

---

## Partie 6 — Récap commandes

| Action                | Commande                                                                     |
| --------------------- | ---------------------------------------------------------------------------- |
| Créer l'env           | `python -m venv .venv`                                                       |
| Activer (Windows)     | `.venv\Scripts\activate`                                                     |
| Activer (Linux/Mac)   | `source .venv/bin/activate`                                                  |
| Désactiver            | `deactivate`                                                                 |
| Installer FastAPI     | `pip install "fastapi[standard]"`                                            |
| Installer SQLAlchemy  | `pip install sqlalchemy`                                                     |
| Installer auth (JWT)  | `pip install "passlib[bcrypt]" "python-jose[cryptography]" python-multipart` |
| Lancer le serveur     | `uvicorn app.main:app --reload`                                              |
| Geler les dépendances | `pip freeze > requirements.txt`                                              |
| Réinstaller           | `pip install -r requirements.txt`                                            |

pour generer une cles secrete :
python -c "import secrets; print(secrets.token_hex(32))"
