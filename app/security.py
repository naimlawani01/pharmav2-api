from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status, Request, Cookie
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
import bcrypt
from sqlalchemy.orm import Session

from app.database import get_db, settings
from app.models import User, Pharmacie
from app.schemas import TokenData


SECRET_KEY = settings.secret_key
REFRESH_SECRET_KEY = settings.refresh_secret_key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes
REFRESH_TOKEN_EXPIRE_DAYS = settings.refresh_token_expire_days


# Context pour bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def truncate_password(password: str, max_bytes: int = 72) -> bytes:
    """Tronque un mot de passe à max_bytes si nécessaire"""
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > max_bytes:
        return password_bytes[:max_bytes]
    return password_bytes


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie un mot de passe hashé avec bcrypt"""
    # Tronquer à 72 bytes pour bcrypt
    password_bytes = truncate_password(plain_password, 72)
    hashed_bytes = hashed_password.encode('utf-8')
    
    try:
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    """Hash un mot de passe avec bcrypt (tronque automatiquement à 72 bytes)"""
    # Tronquer à 72 bytes pour éviter l'erreur bcrypt
    password_bytes = truncate_password(password, 72)
    
    # Générer le hash avec bcrypt
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, REFRESH_SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str, token_type: str = "access") -> Optional[dict]:
    try:
        secret = REFRESH_SECRET_KEY if token_type == "refresh" else SECRET_KEY
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        if payload.get("type") != token_type:
            return None
        return payload
    except JWTError:
        return None


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.mot_de_passe):
        return None
    return user


def get_current_user(
    access_token: Optional[str] = Cookie(None, alias="access_token"),
    authorization: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Récupère l'utilisateur courant depuis un cookie ou un token Bearer.
    Priorité: cookie > Bearer token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentification requise",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Priorité au cookie si disponible
    token = access_token if access_token else authorization
    
    if not token:
        raise credentials_exception
    
    payload = decode_token(token, "access")
    if not payload:
        raise credentials_exception
    
    subject: str = payload.get("sub")
    if not subject:
        raise credentials_exception
    
    user = get_user_by_email(db, email=subject)
    if user is None:
        raise credentials_exception
    
    return user


def role_required(*allowed_roles: str):
    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permissions insuffisantes")
        return current_user

    return dependency


def pharmacist_owns_pharmacy(pharmacy_id_param: int, current_user: User) -> None:
    if current_user.role == "pharmacien":
        if current_user.pharmacie_id is None or current_user.pharmacie_id != pharmacy_id_param:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès refusé à cette pharmacie")


# Configuration des cookies
def get_cookie_settings(expires_in_seconds: int):
    """Retourne les paramètres sécurisés pour les cookies"""
    return {
        "httponly": True,  # Protège contre XSS
        "secure": True,  # HTTPS seulement (désactiver en développement HTTP)
        "samesite": "lax",  # Protection CSRF modérée
        "max_age": expires_in_seconds,
        "path": "/",
    }

