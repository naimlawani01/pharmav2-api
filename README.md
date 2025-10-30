# API Pharmacie - FastAPI + PostgreSQL

API REST pour gérer une base de données de produits pharmaceutiques et leur disponibilité dans les pharmacies.

## 🚀 Fonctionnalités

- **Gestion des produits** (CRUD complet)
- **Gestion des pharmacies** (CRUD complet)
- **Gestion des stocks** (CRUD complet)
- **Recherche de produits** par nom avec liste des pharmacies où ils sont disponibles
- **Filtrage géographique** : tri par distance si coordonnées GPS disponibles
- **Prix personnalisés** : chaque pharmacie peut avoir son propre prix pour un produit

## 📋 Prérequis

- Python 3.11+
- PostgreSQL 15+
- Docker et Docker Compose (optionnel, pour faciliter le déploiement)

## 🔧 Installation

### Option 1 : Avec Docker (Recommandé)

1. Clonez le projet et naviguez dans le dossier :
```bash
cd pharmacy
```

2. Lancez les services (API + PostgreSQL) :
```bash
docker-compose up -d
```

3. Exécutez les migrations :
```bash
docker-compose exec api alembic revision --autogenerate -m "Initial migration"
docker-compose exec api alembic upgrade head
```

4. (Optionnel) Remplir la base avec des données d'exemple :
```bash
docker-compose exec api python scripts/seed_data.py
```

L'API sera accessible sur `http://localhost:8000`

### Option 2 : Installation manuelle

1. Créez un environnement virtuel :
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

2. Installez les dépendances :
```bash
pip install -r requirements.txt
```

3. Configurez PostgreSQL et créez un fichier `.env` :
```bash
cp .env.example .env
```

Éditez `.env` avec vos paramètres :
```
DATABASE_URL=postgresql://user:password@localhost:5432/pharmacy_db
```

4. Créez la base de données PostgreSQL :
```bash
createdb pharmacy_db
```

5. Exécutez les migrations :
```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

6. (Optionnel) Remplir la base avec des données d'exemple :
```bash
python scripts/seed_data.py
```

7. Lancez l'application :
```bash
uvicorn app.main:app --reload
```

## 📚 Documentation API

Une fois l'API lancée, accédez à la documentation interactive :
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

## 🔌 Exemples d'appels API

### Authentification Professionnelle avec Cookies

#### 🔐 Inscription

**Client** :
```bash
http POST http://localhost:8000/api/auth/register \
  nom="Alice" email="alice@example.com" mot_de_passe="Secret123!" role="client"
```

**Pharmacien** (lié à une pharmacie existante) :
```bash
http POST http://localhost:8000/api/auth/register \
  nom="Paul" email="paul@pharma.com" mot_de_passe="Secret123!" role="pharmacien" pharmacie_id:=1
```

#### 🔑 Connexion (avec Cookies HTTP-Only sécurisés)

**Option 1: Avec cookies (recommandé pour frontend web)**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=Secret123!" \
  -c cookies.txt
```

Les cookies sont automatiquement stockés dans `cookies.txt`. Ensuite :
```bash
curl http://localhost:8000/api/auth/me -b cookies.txt
```

**Option 2: Sans cookies (retourne le token dans le body)**
```bash
curl -X POST "http://localhost:8000/api/auth/login?use_cookie=false" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=Secret123!"
```

#### 🔄 Rafraîchir le token
```bash
curl -X POST http://localhost:8000/api/auth/refresh -b cookies.txt
```

#### 🚪 Déconnexion
```bash
curl -X POST http://localhost:8000/api/auth/logout -b cookies.txt
```

#### 👤 Qui suis-je
```bash
# Avec cookies
curl http://localhost:8000/api/auth/me -b cookies.txt

# Ou avec token Bearer
TOKEN=eyJ...
curl http://localhost:8000/api/auth/me -H "Authorization: Bearer $TOKEN"
```

### 🔒 Sécurité des cookies

✅ **HTTP-Only** : Protège contre XSS  
✅ **SameSite=Lax** : Protection contre CSRF  
✅ **Secure** : HTTPS en production  
✅ **Refresh Token** : Rotation automatique des tokens (15min access, 7j refresh)  
✅ **Récupération automatique** : Les cookies sont envoyés automatiquement par le navigateur  

### 📋 Rôles et permissions

- **Admin uniquement** : création/mise à jour/suppression des produits et pharmacies
- **Pharmacien/Admin** : création/mise à jour/suppression des stocks
- **Un pharmacien ne peut gérer que les stocks de sa propre pharmacie**
- Tous les rôles peuvent lire les données publiques (produits, pharmacies, recherche)

### Créer un produit

```bash
# Avec curl
curl -X POST "http://localhost:8000/api/produits/" \
  -H "Content-Type: application/json" \
  -d '{
    "nom": "Paracétamol 500mg",
    "description": "Analgésique et antipyrétique",
    "categorie": "Antalgique",
    "prix_unitaire": 2.50
  }'

# Avec httpie
http POST http://localhost:8000/api/produits/ \
  nom="Paracétamol 500mg" \
  description="Analgésique et antipyrétique" \
  categorie="Antalgique" \
  prix_unitaire:=2.50
```

### Lister tous les produits

```bash
curl http://localhost:8000/api/produits/

# Avec pagination
curl http://localhost:8000/api/produits/?skip=0&limit=10
```

### Récupérer un produit par ID

```bash
curl http://localhost:8000/api/produits/1
```

### Mettre à jour un produit

```bash
curl -X PUT "http://localhost:8000/api/produits/1" \
  -H "Content-Type: application/json" \
  -d '{
    "prix_unitaire": 2.75
  }'
```

### Supprimer un produit

```bash
curl -X DELETE http://localhost:8000/api/produits/1
```

### Créer une pharmacie

```bash
curl -X POST "http://localhost:8000/api/pharmacies/" \
  -H "Content-Type: application/json" \
  -d '{
    "nom": "Pharmacie Centrale",
    "adresse": "123 Rue de la République, 75001 Paris",
    "latitude": 48.8566,
    "longitude": 2.3522,
    "telephone": "+33123456789"
  }'

# Avec httpie
http POST http://localhost:8000/api/pharmacies/ \
  nom="Pharmacie Centrale" \
  adresse="123 Rue de la République, 75001 Paris" \
  latitude:=48.8566 \
  longitude:=2.3522 \
  telephone="+33123456789"
```

### Créer un stock (associer un produit à une pharmacie)

```bash
curl -X POST "http://localhost:8000/api/stocks/" \
  -H "Content-Type: application/json" \
  -d '{
    "produit_id": 1,
    "pharmacie_id": 1,
    "quantite_disponible": 50,
    "prix": 2.45
  }'

# Avec httpie
http POST http://localhost:8000/api/stocks/ \
  produit_id:=1 \
  pharmacie_id:=1 \
  quantite_disponible:=50 \
  prix:=2.45
```

### Rechercher un produit par nom

```bash
# Recherche simple
curl "http://localhost:8000/api/recherche/produit?nom=Paracétamol"

# Recherche avec tri par distance (si latitude/longitude disponibles)
curl "http://localhost:8000/api/recherche/produit?nom=Paracétamol&latitude=48.8566&longitude=2.3522"

# Avec httpie
http GET http://localhost:8000/api/recherche/produit \
  nom=="Paracétamol" \
  latitude==48.8566 \
  longitude==2.3522
```

**Réponse exemple :**
```json
[
  {
    "produit_id": 1,
    "produit_nom": "Paracétamol 500mg",
    "pharmacie_id": 1,
    "pharmacie_nom": "Pharmacie Centrale",
    "pharmacie_adresse": "123 Rue de la République, 75001 Paris",
    "pharmacie_latitude": 48.8566,
    "pharmacie_longitude": 2.3522,
    "pharmacie_telephone": "+33123456789",
    "quantite_disponible": 50,
    "prix": 2.45,
    "distance_km": 0.5
  }
]
```

### Lister les stocks d'une pharmacie

```bash
curl "http://localhost:8000/api/stocks/?pharmacie_id=1"
```

### Lister les stocks d'un produit

```bash
curl "http://localhost:8000/api/stocks/?produit_id=1"
```

## 🗄️ Structure de la base de données

### Table `produits`
- `id` (PK)
- `nom`
- `description`
- `categorie`
- `prix_unitaire`

### Table `pharmacies`
- `id` (PK)
- `nom`
- `adresse`
- `latitude`
- `longitude`
- `telephone`

### Table `stocks`
- `id` (PK)
- `produit_id` (FK)
- `pharmacie_id` (FK)
- `quantite_disponible`
- `prix` (optionnel, prix spécifique à la pharmacie)

## 🔄 Migrations Alembic

### Créer une nouvelle migration

```bash
alembic revision --autogenerate -m "Description de la migration"
```

### Appliquer les migrations

```bash
alembic upgrade head
```

### Revenir en arrière

```bash
alembic downgrade -1
```

## 🧪 Test de l'API

Après avoir lancé l'API, testez les endpoints via la documentation interactive à `/docs`, ou utilisez les exemples curl/httpie ci-dessus.

### Exemple de flux complet

1. Créer un produit
2. Créer des pharmacies
3. Créer des stocks (associer produits aux pharmacies)
4. Rechercher un produit pour voir où il est disponible

## 🌐 CORS

L'API est configurée pour accepter les requêtes depuis n'importe quelle origine (pour le développement). En production, modifiez `app/main.py` pour restreindre les origines autorisées.

## 🚀 Préparation pour Frontend

L'API est prête à être consommée par :
- **React** : utilisez `fetch` ou une bibliothèque comme `axios`
- **React Native** : même principe
- **Autres frameworks** : l'API REST standard fonctionne avec n'importe quel client HTTP

Exemple avec React :
```javascript
// Recherche de produit
const response = await fetch(
  'http://localhost:8000/api/recherche/produit?nom=Paracétamol&latitude=48.8566&longitude=2.3522'
);
const data = await response.json();
```

## 📝 Variables d'environnement

Copiez `.env.example` vers `.env` et configurez :

- `DATABASE_URL` : URL de connexion PostgreSQL
- `API_HOST` : Hôte de l'API (optionnel, défaut: 0.0.0.0)
- `API_PORT` : Port de l'API (optionnel, défaut: 8000)

## 🐛 Dépannage

### Erreur de connexion à PostgreSQL

Vérifiez que PostgreSQL est lancé et que les identifiants dans `.env` sont corrects.

### Erreur lors des migrations

Assurez-vous que la base de données existe :
```bash
createdb pharmacy_db
```

### Port déjà utilisé

Changez le port dans `docker-compose.yml` ou lancez avec un port différent :
```bash
uvicorn app.main:app --port 8001
```

## 📄 Licence

Ce projet est fourni à des fins éducatives.

