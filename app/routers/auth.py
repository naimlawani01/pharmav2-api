from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Pharmacie
from app.schemas import UserCreate, UserOut, Token, MeOut
from app.security import get_password_hash, authenticate_user, create_access_token, get_current_user


router = APIRouter()


@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")

    if user.role == "pharmacien" and user.pharmacie_id is None:
        raise HTTPException(status_code=400, detail="pharmacie_id est requis pour un pharmacien")

    if user.pharmacie_id is not None:
        pharmacie = db.query(Pharmacie).filter(Pharmacie.id == user.pharmacie_id).first()
        if pharmacie is None:
            raise HTTPException(status_code=404, detail="Pharmacie associée introuvable")

    hashed = get_password_hash(user.mot_de_passe)
    db_user = User(
        nom=user.nom,
        email=user.email,
        mot_de_passe=hashed,
        role=user.role,
        pharmacie_id=user.pharmacie_id,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.post("/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=60)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    return Token(access_token=access_token)


@router.get("/auth/me", response_model=MeOut)
def me(current_user: User = Depends(get_current_user)):
    pharmacie = None
    if current_user.role == "pharmacien" and current_user.pharmacie is not None:
        pharmacie = current_user.pharmacie
    return MeOut(
        id=current_user.id,
        nom=current_user.nom,
        email=current_user.email,
        role=current_user.role,
        pharmacie=pharmacie,
    )


