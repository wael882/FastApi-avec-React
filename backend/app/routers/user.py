from fastapi import APIRouter
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.schemas.user import UserCreate, UserOut
from app.models.user import User
from fastapi import HTTPException
from app.core.security import hash_password, verify_password
from app.schemas.user import UserLogin
from app.core.security import create_token


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(data:UserCreate, db: Session =Depends(get_db)):
    password = hash_password(data.password)
    db_user = User(name=data.name, email=data.email, hashed_password=password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login")
def login(user: UserLogin, db: Session =Depends(get_db)):
    email = user.email
    password = user.password
    db_user = db.query(User).filter(User.email == email).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="Email ou mot de passe invalide")
    verify = verify_password(password, db_user.hashed_password)
    if not verify:
        raise HTTPException(status_code=400, detail="Email ou mot de passe invalide")
    token = create_token(db_user.id)
    return {"access_token": token, "token_type": "bearer"}

