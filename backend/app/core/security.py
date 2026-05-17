import bcrypt
import os 
from jose import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import Depends, HTTPException
from app.models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv() #chargement des variables d'environnement à partir du fichier .env

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
bearer_scheme = HTTPBearer()



def create_token(user_id: int):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(tz=timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


#hashage du mot de passe en utilisant bcrypt
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


#verification du mot de passe en comparent le mot de passe en clair avec le mot de passe hashé
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())  


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),db: Session = Depends(get_db)):
    try:
        decode = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = decode.get("sub")
        user = db.query(User).filter(User.id == user_id).first()
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    return user
    