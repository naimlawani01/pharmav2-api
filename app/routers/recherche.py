from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
import math
from app.database import get_db
from app.models import Produit, Pharmacie, Stock
from app.schemas import ProduitDisponible

router = APIRouter()


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcule la distance en kilomètres entre deux points GPS (formule de Haversine)"""
    R = 6371  # Rayon de la Terre en km
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


@router.get("/recherche/produit", response_model=List[ProduitDisponible])
def rechercher_produit(
    nom: str = Query(..., description="Nom du produit à rechercher"),
    latitude: Optional[float] = Query(None, description="Latitude pour le tri par distance"),
    longitude: Optional[float] = Query(None, description="Longitude pour le tri par distance"),
    db: Session = Depends(get_db)
):
    """
    Rechercher un produit par nom et retourner les pharmacies où il est disponible.
    
    Si latitude et longitude sont fournies, les résultats sont triés par distance.
    """
    # Rechercher les produits correspondant au nom (insensible à la casse, partiel)
    produits = db.query(Produit).filter(
        Produit.nom.ilike(f"%{nom}%")
    ).all()
    
    if not produits:
        raise HTTPException(status_code=404, detail=f"Aucun produit trouvé avec le nom '{nom}'")
    
    # Collecter tous les stocks pour ces produits
    produit_ids = [p.id for p in produits]
    stocks = db.query(Stock).filter(
        and_(
            Stock.produit_id.in_(produit_ids),
            Stock.quantite_disponible > 0  # Uniquement les stocks disponibles
        )
    ).all()
    
    if not stocks:
        raise HTTPException(
            status_code=404, 
            detail=f"Le produit '{nom}' n'est disponible dans aucune pharmacie"
        )
    
    # Construire les résultats
    results = []
    for stock in stocks:
        produit = next(p for p in produits if p.id == stock.produit_id)
        
        result = ProduitDisponible(
            produit_id=produit.id,
            produit_nom=produit.nom,
            pharmacie_id=stock.pharmacie_id,
            pharmacie_nom=stock.pharmacie.nom,
            pharmacie_adresse=stock.pharmacie.adresse,
            pharmacie_latitude=stock.pharmacie.latitude,
            pharmacie_longitude=stock.pharmacie.longitude,
            pharmacie_telephone=stock.pharmacie.telephone,
            quantite_disponible=stock.quantite_disponible,
            prix=stock.prix if stock.prix else produit.prix_unitaire
        )
        
        # Calculer la distance si les coordonnées sont disponibles
        if latitude and longitude and stock.pharmacie.latitude and stock.pharmacie.longitude:
            result.distance_km = calculate_distance(
                latitude,
                longitude,
                stock.pharmacie.latitude,
                stock.pharmacie.longitude
            )
        
        results.append(result)
    
    # Trier par distance si les coordonnées sont fournies
    if latitude and longitude:
        results.sort(key=lambda x: x.distance_km if x.distance_km else float('inf'))
    
    return results

