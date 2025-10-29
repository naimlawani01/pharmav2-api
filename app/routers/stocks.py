from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Stock, Produit, Pharmacie
from app.schemas import Stock as StockSchema, StockCreate, StockUpdate
from app.security import get_current_user, role_required
from app.models import User

router = APIRouter()


@router.post("/stocks/", response_model=StockSchema, status_code=201)
def create_stock(
    stock: StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("pharmacien", "admin")),
):
    """Créer un nouveau stock"""
    # Vérifier que le produit et la pharmacie existent
    produit = db.query(Produit).filter(Produit.id == stock.produit_id).first()
    if produit is None:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    pharmacie = db.query(Pharmacie).filter(Pharmacie.id == stock.pharmacie_id).first()
    if pharmacie is None:
        raise HTTPException(status_code=404, detail="Pharmacie non trouvée")
    
    # Vérifier si un stock existe déjà pour ce couple produit/pharmacie
    existing_stock = db.query(Stock).filter(
        Stock.produit_id == stock.produit_id,
        Stock.pharmacie_id == stock.pharmacie_id
    ).first()
    
    if existing_stock:
        raise HTTPException(
            status_code=400,
            detail="Un stock existe déjà pour ce produit dans cette pharmacie. Utilisez PUT pour le mettre à jour."
        )
    
    # Si pharmacien, restreindre à sa propre pharmacie
    if current_user.role == "pharmacien":
        if current_user.pharmacie_id != stock.pharmacie_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès interdit pour cette pharmacie")

    db_stock = Stock(**stock.model_dump())
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock


@router.get("/stocks/", response_model=List[StockSchema])
def read_stocks(
    skip: int = 0,
    limit: int = 100,
    produit_id: int = None,
    pharmacie_id: int = None,
    db: Session = Depends(get_db)
):
    """Récupérer tous les stocks (paginé, avec filtres optionnels)"""
    query = db.query(Stock)
    
    if produit_id:
        query = query.filter(Stock.produit_id == produit_id)
    if pharmacie_id:
        query = query.filter(Stock.pharmacie_id == pharmacie_id)
    
    stocks = query.offset(skip).limit(limit).all()
    return stocks


@router.get("/stocks/{stock_id}", response_model=StockSchema)
def read_stock(stock_id: int, db: Session = Depends(get_db)):
    """Récupérer un stock par son ID"""
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if stock is None:
        raise HTTPException(status_code=404, detail="Stock non trouvé")
    return stock


@router.put("/stocks/{stock_id}", response_model=StockSchema)
def update_stock(
    stock_id: int,
    stock: StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("pharmacien", "admin")),
):
    """Mettre à jour un stock"""
    db_stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if db_stock is None:
        raise HTTPException(status_code=404, detail="Stock non trouvé")
    
    # Si pharmacien, restreindre à sa propre pharmacie
    if current_user.role == "pharmacien":
        if current_user.pharmacie_id != db_stock.pharmacie_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès interdit pour cette pharmacie")

    update_data = stock.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_stock, field, value)
    
    db.commit()
    db.refresh(db_stock)
    return db_stock


@router.delete("/stocks/{stock_id}", status_code=204)
def delete_stock(
    stock_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("pharmacien", "admin")),
):
    """Supprimer un stock"""
    db_stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if db_stock is None:
        raise HTTPException(status_code=404, detail="Stock non trouvé")
    
    # Si pharmacien, restreindre à sa propre pharmacie
    if current_user.role == "pharmacien":
        if current_user.pharmacie_id != db_stock.pharmacie_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès interdit pour cette pharmacie")

    db.delete(db_stock)
    db.commit()
    return None

