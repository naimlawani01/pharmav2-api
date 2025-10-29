from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Pharmacie
from app.schemas import Pharmacie as PharmacieSchema, PharmacieCreate, PharmacieUpdate
from app.security import role_required
from app.models import User

router = APIRouter()


@router.post("/pharmacies/", response_model=PharmacieSchema, status_code=201)
def create_pharmacie(pharmacie: PharmacieCreate, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Créer une nouvelle pharmacie"""
    db_pharmacie = Pharmacie(**pharmacie.model_dump())
    db.add(db_pharmacie)
    db.commit()
    db.refresh(db_pharmacie)
    return db_pharmacie


@router.get("/pharmacies/", response_model=List[PharmacieSchema])
def read_pharmacies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Récupérer toutes les pharmacies (paginé)"""
    pharmacies = db.query(Pharmacie).offset(skip).limit(limit).all()
    return pharmacies


@router.get("/pharmacies/{pharmacie_id}", response_model=PharmacieSchema)
def read_pharmacie(pharmacie_id: int, db: Session = Depends(get_db)):
    """Récupérer une pharmacie par son ID"""
    pharmacie = db.query(Pharmacie).filter(Pharmacie.id == pharmacie_id).first()
    if pharmacie is None:
        raise HTTPException(status_code=404, detail="Pharmacie non trouvée")
    return pharmacie


@router.put("/pharmacies/{pharmacie_id}", response_model=PharmacieSchema)
def update_pharmacie(pharmacie_id: int, pharmacie: PharmacieUpdate, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Mettre à jour une pharmacie"""
    db_pharmacie = db.query(Pharmacie).filter(Pharmacie.id == pharmacie_id).first()
    if db_pharmacie is None:
        raise HTTPException(status_code=404, detail="Pharmacie non trouvée")
    
    update_data = pharmacie.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_pharmacie, field, value)
    
    db.commit()
    db.refresh(db_pharmacie)
    return db_pharmacie


@router.delete("/pharmacies/{pharmacie_id}", status_code=204)
def delete_pharmacie(pharmacie_id: int, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Supprimer une pharmacie"""
    db_pharmacie = db.query(Pharmacie).filter(Pharmacie.id == pharmacie_id).first()
    if db_pharmacie is None:
        raise HTTPException(status_code=404, detail="Pharmacie non trouvée")
    
    db.delete(db_pharmacie)
    db.commit()
    return None

