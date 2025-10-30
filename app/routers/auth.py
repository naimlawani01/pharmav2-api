from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status, Response, Cookie
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Pharmacie
from app.schemas import UserCreate, UserOut, Token, MeOut
from app.security import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    get_cookie_settings,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
)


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


@router.post("/auth/login")
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    use_cookie: bool = True,  # Option pour désactiver les cookies
):
    """
    Connexion avec support cookies HTTP-only sécurisés.
    Les cookies sont plus sûrs que les tokens dans le localStorage.
    """
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Créer les tokens
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    refresh_token = create_refresh_token(data={"sub": user.email}, expires_delta=refresh_token_expires)
    
    # Si cookies activés, les définir dans la réponse
    if use_cookie:
        cookie_settings_access = get_cookie_settings(ACCESS_TOKEN_EXPIRE_MINUTES * 60)
        cookie_settings_refresh = get_cookie_settings(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60)
        
        # Désactiver secure en développement HTTP
        cookie_settings_access["secure"] = False
        cookie_settings_refresh["secure"] = False
        
        response.set_cookie(key="access_token", value=access_token, **cookie_settings_access)
        response.set_cookie(key="refresh_token", value=refresh_token, **cookie_settings_refresh)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "nom": user.nom,
            "email": user.email,
            "role": user.role,
            "pharmacie_id": user.pharmacie_id,
        }
    }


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


@router.post("/auth/refresh")
def refresh_token(
    response: Response,
    refresh_token: str = Cookie(None, alias="refresh_token"),
    db: Session = Depends(get_db),
):
    """
    Rafraîchir le token d'accès avec le refresh token
    """
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token manquant"
        )
    
    payload = decode_token(refresh_token, "refresh")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalide"
        )
    
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Utilisateur non trouvé")
    
    # Générer un nouveau access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    
    # Mettre à jour le cookie
    cookie_settings = get_cookie_settings(ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    cookie_settings["secure"] = False  # Désactiver en développement
    response.set_cookie(key="access_token", value=access_token, **cookie_settings)
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/auth/logout")
def logout(response: Response, current_user: User = Depends(get_current_user)):
    """
    Déconnexion - Supprime les cookies
    """
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    return {"message": "Déconnexion réussie"}


