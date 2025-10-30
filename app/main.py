from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, settings
from app.routers import produits, pharmacies, recherche, stocks
from app.routers import auth

# Créer les tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Pharmacie",
    description="API pour gérer les produits pharmaceutiques et leur disponibilité dans les pharmacies",
    version="1.0.0"
)

# Configuration CORS pour permettre les requêtes depuis un frontend (via env)
origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
allow_credentials = True
if origins == ["*"]:
    allow_credentials = False

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routers
app.include_router(produits.router, prefix="/api", tags=["produits"])
app.include_router(pharmacies.router, prefix="/api", tags=["pharmacies"])
app.include_router(stocks.router, prefix="/api", tags=["stocks"])
app.include_router(recherche.router, prefix="/api", tags=["recherche"])
app.include_router(auth.router, prefix="/api", tags=["auth"])


@app.get("/")
async def root():
    return {
        "message": "API Pharmacie - Accédez à /docs pour la documentation interactive",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

