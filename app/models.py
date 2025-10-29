from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class Produit(Base):
    __tablename__ = "produits"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    categorie = Column(String(100))
    prix_unitaire = Column(Float, nullable=False)
    
    # Relation avec Stock
    stocks = relationship("Stock", back_populates="produit", cascade="all, delete-orphan")


class Pharmacie(Base):
    __tablename__ = "pharmacies"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    adresse = Column(String(500))
    latitude = Column(Float)
    longitude = Column(Float)
    telephone = Column(String(20))
    
    # Relation avec Stock
    stocks = relationship("Stock", back_populates="pharmacie", cascade="all, delete-orphan")
    # Relation avec User (pharmaciens)
    utilisateurs = relationship("User", back_populates="pharmacie")


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    produit_id = Column(Integer, ForeignKey("produits.id"), nullable=False)
    pharmacie_id = Column(Integer, ForeignKey("pharmacies.id"), nullable=False)
    quantite_disponible = Column(Integer, nullable=False, default=0)
    prix = Column(Float, nullable=True)  # Prix spécifique à cette pharmacie (bonus)
    
    # Relations
    produit = relationship("Produit", back_populates="stocks")
    pharmacie = relationship("Pharmacie", back_populates="stocks")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
    )

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    mot_de_passe = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="client")  # client, pharmacien, admin
    pharmacie_id = Column(Integer, ForeignKey("pharmacies.id"), nullable=True)

    pharmacie = relationship("Pharmacie", back_populates="utilisateurs")

