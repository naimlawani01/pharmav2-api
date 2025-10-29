from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Produit
from app.schemas import Produit as ProduitSchema, ProduitCreate, ProduitUpdate
from app.security import role_required
from app.models import User

router = APIRouter()


@router.post("/produits/", response_model=ProduitSchema, status_code=201)
def create_produit(produit: ProduitCreate, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Créer un nouveau produit"""
    db_produit = Produit(**produit.model_dump())
    db.add(db_produit)
    db.commit()
    db.refresh(db_produit)
    return db_produit


@router.get("/produits/", response_model=List[ProduitSchema])
def read_produits(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Récupérer tous les produits (paginé)"""
    produits = db.query(Produit).offset(skip).limit(limit).all()
    return produits


@router.get("/produits/{produit_id}", response_model=ProduitSchema)
def read_produit(produit_id: int, db: Session = Depends(get_db)):
    """Récupérer un produit par son ID"""
    produit = db.query(Produit).filter(Produit.id == produit_id).first()
    if produit is None:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return produit


@router.put("/produits/{produit_id}", response_model=ProduitSchema)
def update_produit(produit_id: int, produit: ProduitUpdate, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Mettre à jour un produit"""
    db_produit = db.query(Produit).filter(Produit.id == produit_id).first()
    if db_produit is None:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    update_data = produit.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_produit, field, value)
    
    db.commit()
    db.refresh(db_produit)
    return db_produit


@router.delete("/produits/{produit_id}", status_code=204)
def delete_produit(produit_id: int, db: Session = Depends(get_db), current_user: User = Depends(role_required("admin"))):
    """Supprimer un produit"""
    db_produit = db.query(Produit).filter(Produit.id == produit_id).first()
    if db_produit is None:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    db.delete(db_produit)
    db.commit()
    return None

