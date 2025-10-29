"""
Script pour initialiser la base de données avec des données d'exemple.
Utilisation: python scripts/seed_data.py
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models import Produit, Pharmacie, Stock


def seed_data():
    db = SessionLocal()
    
    try:
        # Vérifier si des données existent déjà
        if db.query(Produit).count() > 0:
            print("La base de données contient déjà des données. Passer...")
            return
        
        # Créer des produits
        produits = [
            Produit(
                nom="Paracétamol 500mg",
                description="Analgésique et antipyrétique. Soulage la douleur et la fièvre.",
                categorie="Antalgique",
                prix_unitaire=2.50
            ),
            Produit(
                nom="Ibuprofène 400mg",
                description="Anti-inflammatoire non stéroïdien (AINS). Soulage la douleur et l'inflammation.",
                categorie="Anti-inflammatoire",
                prix_unitaire=3.20
            ),
            Produit(
                nom="Aspirine 500mg",
                description="Analgésique, antipyrétique et anti-inflammatoire.",
                categorie="Antalgique",
                prix_unitaire=2.10
            ),
            Produit(
                nom="Vitamine D3 1000 UI",
                description="Complément alimentaire pour la santé osseuse.",
                categorie="Complément alimentaire",
                prix_unitaire=5.90
            ),
            Produit(
                nom="Doliprane 1000mg",
                description="Paracétamol à haute dose pour adultes.",
                categorie="Antalgique",
                prix_unitaire=3.50
            ),
        ]
        
        for produit in produits:
            db.add(produit)
        db.commit()
        print(f"✓ {len(produits)} produits créés")
        
        # Créer des pharmacies
        pharmacies = [
            Pharmacie(
                nom="Pharmacie Centrale",
                adresse="123 Rue de la République, 75001 Paris",
                latitude=48.8566,
                longitude=2.3522,
                telephone="+33123456789"
            ),
            Pharmacie(
                nom="Pharmacie du Nord",
                adresse="45 Avenue des Champs-Élysées, 75008 Paris",
                latitude=48.8698,
                longitude=2.3070,
                telephone="+33198765432"
            ),
            Pharmacie(
                nom="Pharmacie Sud",
                adresse="78 Boulevard Saint-Germain, 75005 Paris",
                latitude=48.8534,
                longitude=2.3488,
                telephone="+33111223344"
            ),
            Pharmacie(
                nom="Pharmacie Ouest",
                adresse="12 Place de la Bastille, 75011 Paris",
                latitude=48.8532,
                longitude=2.3692,
                telephone="+33155667788"
            ),
        ]
        
        for pharmacie in pharmacies:
            db.add(pharmacie)
        db.commit()
        print(f"✓ {len(pharmacies)} pharmacies créées")
        
        # Récupérer les IDs après commit
        produits = db.query(Produit).all()
        pharmacies = db.query(Pharmacie).all()
        
        # Créer des stocks
        stocks = [
            # Paracétamol 500mg
            Stock(
                produit_id=produits[0].id,
                pharmacie_id=pharmacies[0].id,
                quantite_disponible=50,
                prix=2.45
            ),
            Stock(
                produit_id=produits[0].id,
                pharmacie_id=pharmacies[1].id,
                quantite_disponible=30,
                prix=2.60
            ),
            Stock(
                produit_id=produits[0].id,
                pharmacie_id=pharmacies[2].id,
                quantite_disponible=75,
                prix=2.40
            ),
            # Ibuprofène 400mg
            Stock(
                produit_id=produits[1].id,
                pharmacie_id=pharmacies[0].id,
                quantite_disponible=40,
                prix=3.15
            ),
            Stock(
                produit_id=produits[1].id,
                pharmacie_id=pharmacies[1].id,
                quantite_disponible=20,
                prix=3.30
            ),
            # Aspirine 500mg
            Stock(
                produit_id=produits[2].id,
                pharmacie_id=pharmacies[1].id,
                quantite_disponible=60,
                prix=2.05
            ),
            Stock(
                produit_id=produits[2].id,
                pharmacie_id=pharmacies[3].id,
                quantite_disponible=25,
                prix=2.15
            ),
            # Vitamine D3
            Stock(
                produit_id=produits[3].id,
                pharmacie_id=pharmacies[0].id,
                quantite_disponible=100,
                prix=5.75
            ),
            Stock(
                produit_id=produits[3].id,
                pharmacie_id=pharmacies[2].id,
                quantite_disponible=80,
                prix=5.90
            ),
            # Doliprane 1000mg
            Stock(
                produit_id=produits[4].id,
                pharmacie_id=pharmacies[0].id,
                quantite_disponible=35,
                prix=3.45
            ),
            Stock(
                produit_id=produits[4].id,
                pharmacie_id=pharmacies[3].id,
                quantite_disponible=50,
                prix=3.55
            ),
        ]
        
        for stock in stocks:
            db.add(stock)
        db.commit()
        print(f"✓ {len(stocks)} stocks créés")
        
        print("\n✅ Données d'exemple créées avec succès!")
        print("\nVous pouvez maintenant tester l'API:")
        print("  - Recherche: GET /api/recherche/produit?nom=Paracétamol")
        print("  - Documentation: http://localhost:8000/docs")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l'insertion des données: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()

