from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime


# Schemas pour Produit
class ProduitBase(BaseModel):
    nom: str
    description: Optional[str] = None
    categorie: Optional[str] = None
    prix_unitaire: float


class ProduitCreate(ProduitBase):
    pass


class ProduitUpdate(BaseModel):
    nom: Optional[str] = None
    description: Optional[str] = None
    categorie: Optional[str] = None
    prix_unitaire: Optional[float] = None


class Produit(ProduitBase):
    id: int

    class Config:
        from_attributes = True


# Schemas pour Pharmacie
class PharmacieBase(BaseModel):
    nom: str
    adresse: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    telephone: Optional[str] = None


class PharmacieCreate(PharmacieBase):
    pass


class PharmacieUpdate(BaseModel):
    nom: Optional[str] = None
    adresse: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    telephone: Optional[str] = None


class Pharmacie(PharmacieBase):
    id: int

    class Config:
        from_attributes = True


# Schemas pour Stock
class StockBase(BaseModel):
    produit_id: int
    pharmacie_id: int
    quantite_disponible: int
    prix: Optional[float] = None


class StockCreate(StockBase):
    pass


class StockUpdate(BaseModel):
    quantite_disponible: Optional[int] = None
    prix: Optional[float] = None


class Stock(StockBase):
    id: int

    class Config:
        from_attributes = True


# Schema pour la réponse de recherche de produit
class ProduitDisponible(BaseModel):
    produit_id: int
    produit_nom: str
    pharmacie_id: int
    pharmacie_nom: str
    pharmacie_adresse: Optional[str]
    pharmacie_latitude: Optional[float]
    pharmacie_longitude: Optional[float]
    pharmacie_telephone: Optional[str]
    quantite_disponible: int
    prix: Optional[float]  # Prix dans cette pharmacie
    distance_km: Optional[float] = None  # Distance calculée si coordonnées disponibles

    class Config:
        from_attributes = True


# Schemas pour Utilisateur / Auth
class UserBase(BaseModel):
    nom: str
    email: EmailStr
    role: str
    pharmacie_id: Optional[int] = None


class UserCreate(BaseModel):
    nom: str
    email: EmailStr
    mot_de_passe: str
    role: str = "client"
    pharmacie_id: Optional[int] = None
    
    @field_validator('mot_de_passe')
    @classmethod
    def validate_password_length(cls, v: str) -> str:
        """Valider la longueur du mot de passe (bcrypt max 72 bytes)"""
        max_bytes = 72
        if len(v.encode('utf-8')) > max_bytes:
            raise ValueError(f"Le mot de passe ne peut pas dépasser {max_bytes} bytes (environ 72 caractères ASCII)")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "nom": "John Doe",
                "email": "john@example.com",
                "mot_de_passe": "Secret123!",
                "role": "client",
                "pharmacie_id": None
            }
        }


class UserLogin(BaseModel):
    email: EmailStr
    mot_de_passe: str


class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True


class PharmacieLite(BaseModel):
    id: int
    nom: str
    adresse: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    telephone: Optional[str] = None

    class Config:
        from_attributes = True


class MeOut(BaseModel):
    id: int
    nom: str
    email: EmailStr
    role: str
    pharmacie: Optional[PharmacieLite] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    sub: Optional[str] = None

