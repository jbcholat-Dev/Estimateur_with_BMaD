# Architecture - Estimateur Immobilier v2.0

> **Document Type**: Architecture Document  
> **Project**: Estimateur-Immo  
> **Version**: 1.0  
> **Status**: 🟢 Active  
> **Owner**: Jean-Baptiste CHOLAT  
> **Created**: 2025-11-28  
> **Method**: BMad Method (Brownfield Documentation)

---

## 1. Executive Summary

Ce document décrit l'architecture technique de l'**Estimateur Immobilier Chablais/Annemasse**, une application Python/Streamlit permettant d'automatiser l'estimation de biens immobiliers via 4 méthodes complémentaires.

L'architecture suit un pattern **monolithique modulaire** avec séparation claire entre :
- **Controllers UI** (un par EPIC)
- **Services métier** (accès données, APIs externes)
- **Composants réutilisables** (formulaires, cartes, exports)

**Décisions clés** :
- Stack 100% Python (Streamlit + SQLAlchemy + Pydantic v2)
- Base de données Supabase PostgreSQL + PostGIS
- Déploiement cible : Streamlit Cloud

---

## 2. Decision Summary

| Category | Decision | Version | Affects EPICs | Rationale |
|----------|----------|---------|---------------|-----------|
| **Language** | Python | 3.10+ | Tous | Expertise existante, écosystème data science |
| **Frontend** | Streamlit | ≥1.28.0 | Tous | Prototypage rapide, intégration Python native |
| **Database** | PostgreSQL + PostGIS | Supabase hosted | 1, 3, 4, 5 | Données spatiales DVF+ existantes |
| **ORM** | SQLAlchemy | ≥2.0.0 | 1, 3, 4, 5 | Requêtes complexes, PostGIS support |
| **Validation** | Pydantic | ≥2.0.0 | 2, 3, 4 | Validation API responses |
| **HTTP Client** | httpx | ≥0.24.0 | 2, 3, 4 | Async support, modern API |
| **Geocoding** | Google Maps API | - | 1, 2 | Précision, Street View |
| **Maps** | Folium + streamlit-folium | ≥0.14.0 / ≥0.15.0 | 1, 2 | Cartes interactives |
| **Charts** | Plotly | ≥5.0.0 | 1, 2, 5 | Graphiques interactifs |
| **PDF Export** | ReportLab | ≥4.0.0 | 1, 5 | Génération rapports |
| **Deployment** | Streamlit Cloud | - | Tous | Intégration GitHub, gratuit |

---

## 3. Project Structure

```
Estimateur-Immo/
├── main.py                              # Entry point Streamlit (5 onglets)
├── requirements.txt                     # Dépendances Python
├── .env.local                           # Variables d'environnement (gitignored)
├── .gitignore
│
├── docs/                                # Documentation
│   ├── prd.md                           # Product Requirements Document
│   ├── architecture.md                  # CE DOCUMENT
│   ├── bmm-workflow-status.yaml         # Status BMAD
│   └── docs_legacy/                     # Documentation historique
│
├── src/                                 # Code source
│   ├── ui/                              # 🎯 Controllers par EPIC
│   │   ├── __init__.py
│   │   ├── epic_1_dvf.py               # EPIC 1: Comparables Vendus (DVF+)
│   │   ├── epic_2_perplexity.py        # EPIC 2: Comparables en Vente
│   │   ├── epic_3_additionnelle.py     # 🚧 EPIC 3: Méthode Additionnelle
│   │   ├── epic_4_locative.py          # 🚧 EPIC 4: Méthode Locative
│   │   └── epic_5_synthese.py          # 🚧 EPIC 5: Synthèse & Pondération
│   │
│   ├── estimation_algorithm.py          # 🧮 Algorithme de scoring similarité
│   ├── perplexity_retriever.py          # 🌐 Service API Perplexity
│   ├── supabase_data_retriever.py       # 🗄️ Accès DB Supabase/PostGIS
│   │
│   ├── streamlit_components/            # 🧩 Composants UI réutilisables
│   │   ├── __init__.py
│   │   ├── form_input.py               # Formulaire saisie bien (sidebar)
│   │   ├── comparables_table.py        # Tableau comparables interactif
│   │   ├── map_viewer.py               # Carte Folium + markers
│   │   ├── dashboard_metrics.py        # Métriques et KPIs
│   │   └── pdf_export.py               # Export PDF ReportLab
│   │
│   └── utils/                           # 🔧 Utilitaires
│       ├── __init__.py
│       ├── config.py                   # Gestion configuration (.env)
│       ├── geocoding.py                # Google Maps geocoding
│       ├── finance.py                  # Calculs financiers (taux, ajustements)
│       └── street_view.py              # Intégration Street View
│
└── tests/                               # Tests
    ├── unit/
    │   └── test_perplexity_retriever.py
    ├── integration/
    │   ├── test_supabase_connection.py
    │   └── test_phase3_estimations.py
    ├── test_estimation_algorithm.py
    ├── test_streamlit_components.py
    └── test_supabase_retriever.py
```

---

## 4. EPIC to Architecture Mapping

| EPIC | Controller | Services Utilisés | Composants UI |
|------|------------|-------------------|---------------|
| **EPIC 1** | `epic_1_dvf.py` | `supabase_data_retriever`, `estimation_algorithm` | `form_input`, `comparables_table`, `map_viewer`, `dashboard_metrics` |
| **EPIC 2** | `epic_2_perplexity.py` | `perplexity_retriever`, `geocoding` | `comparables_table`, `map_viewer` |
| **EPIC 3** | `epic_3_additionnelle.py` 🚧 | `perplexity_retriever` (prix zone) | `form_input` (champs additionnels) |
| **EPIC 4** | `epic_4_locative.py` 🚧 | `perplexity_retriever` (taux rendement) | `form_input` (champs locatif) |
| **EPIC 5** | `epic_5_synthese.py` 🚧 | Tous (agrégation) | `dashboard_metrics`, `pdf_export` |

---

## 5. Technology Stack Details

### 5.1 Core Technologies

| Layer | Technology | Version | Usage |
|-------|------------|---------|-------|
| **Runtime** | Python | 3.10+ | Langage principal |
| **Framework** | Streamlit | ≥1.28.0 | UI web interactive |
| **Database** | PostgreSQL + PostGIS | Supabase hosted | Stockage DVF+ spatial |
| **ORM** | SQLAlchemy | ≥2.0.0 | Requêtes SQL |
| **Spatial** | GeoAlchemy2 | ≥0.14.0 | Extensions PostGIS |
| **Validation** | Pydantic | ≥2.0.0 | Modèles de données |

### 5.2 Data & Visualization

| Library | Version | Usage |
|---------|---------|-------|
| pandas | ≥1.5.0 | Manipulation données |
| numpy | ≥1.24.0 | Calculs numériques |
| folium | ≥0.14.0 | Cartes interactives |
| streamlit-folium | ≥0.15.0 | Intégration Streamlit |
| plotly | ≥5.0.0 | Graphiques interactifs |
| pyproj | ≥3.6.0 | Conversion coordonnées Lambert93 ↔ WGS84 |
| geopy | ≥2.4.0 | Calculs géographiques |

### 5.3 External Services

| Service | Library | Usage | Budget |
|---------|---------|-------|--------|
| **Supabase** | sqlalchemy + psycopg2 | Base de données | Gratuit (tier free) |
| **Google Maps** | googlemaps | Geocoding, Street View | 200€/mois max |
| **Perplexity API** | httpx | Scan annonces web | Variable |

### 5.4 Integration Points

```
┌─────────────────────────────────────────────────────────────────┐
│                        STREAMLIT APP                            │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    main.py (5 tabs)                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│           │              │              │                       │
│  ┌────────▼────────┐ ┌───▼───┐ ┌───────▼────────┐              │
│  │ epic_1_dvf.py   │ │epic_2 │ │ epic_3/4/5.py  │              │
│  └────────┬────────┘ └───┬───┘ └───────┬────────┘              │
│           │              │              │                       │
│  ┌────────▼──────────────▼──────────────▼────────┐             │
│  │              SERVICES LAYER                    │             │
│  │  ┌──────────────────┐  ┌────────────────────┐ │             │
│  │  │supabase_retriever│  │perplexity_retriever│ │             │
│  │  └────────┬─────────┘  └─────────┬──────────┘ │             │
│  └───────────┼──────────────────────┼────────────┘             │
└──────────────┼──────────────────────┼──────────────────────────┘
               │                      │
    ┌──────────▼──────────┐  ┌────────▼────────┐
    │  SUPABASE (PostGIS) │  │  PERPLEXITY API │
    │  137,517 mutations  │  │  Scan web temps │
    │  DVF+ Chablais      │  │  réel annonces  │
    └─────────────────────┘  └─────────────────┘
               │
    ┌──────────▼──────────┐
    │   GOOGLE MAPS API   │
    │  Geocoding + Street │
    │       View          │
    └─────────────────────┘
```

---

## 6. Implementation Patterns

Ces patterns assurent la cohérence entre tous les agents AI qui implémentent les EPICs.

### 6.1 Controller Pattern (EPIC Controllers)

Chaque EPIC a un controller dédié dans `src/ui/epic_X_*.py` :

```python
# Pattern obligatoire pour epic_X_*.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EPIC X: Description - Controller Streamlit
Phase Y - Description Phase
"""

import streamlit as st
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

def render() -> None:
    """Point d'entrée principal du controller EPIC X"""
    st.header("📊 Titre EPIC X")
    
    # Récupérer bien_params depuis session_state (partagé par EPIC 1)
    bien_params = st.session_state.get('bien_params')
    
    if bien_params is None:
        st.info("💡 Commencez par saisir un bien dans l'onglet EPIC 1")
        return
    
    # Logique spécifique EPIC...
```

**Règles** :
- ✅ Fonction `render()` obligatoire (appelée par `main.py`)
- ✅ Récupérer `bien_params` depuis `st.session_state`
- ✅ Afficher message si `bien_params` est None
- ✅ Logger toutes les erreurs avec `logger.error()`

### 6.2 Service Pattern (Data Retrievers)

Services d'accès aux données dans `src/*_retriever.py` :

```python
# Pattern obligatoire pour services
class MyRetriever:
    """Service de récupération de données X"""
    
    def __init__(self):
        """Initialise les connexions et valide la config"""
        self.api_key = Config.MY_API_KEY
        if not self.api_key:
            logger.error("[ERROR] API_KEY non configurée")
    
    def get_data(self, **params) -> pd.DataFrame:
        """Récupère les données avec paramètres"""
        try:
            # Logique de récupération
            return df
        except Exception as e:
            logger.error(f"Erreur get_data: {e}")
            return pd.DataFrame()
```

**Règles** :
- ✅ Classe avec méthode `__init__` validant la config
- ✅ Retourner `pd.DataFrame` vide en cas d'erreur (jamais None)
- ✅ Logger les erreurs avec contexte

### 6.3 Component Pattern (Streamlit Components)

Composants réutilisables dans `src/streamlit_components/*.py` :

```python
# Pattern obligatoire pour composants
def render_my_component(
    data: pd.DataFrame,
    config: Optional[Dict] = None
) -> Optional[Any]:
    """
    Affiche le composant X.
    
    Args:
        data: DataFrame avec colonnes requises
        config: Configuration optionnelle
    
    Returns:
        Valeur sélectionnée ou None
    """
    if data.empty:
        st.warning("Aucune donnée à afficher")
        return None
    
    # Logique d'affichage...
```

**Règles** :
- ✅ Fonctions préfixées `render_*`
- ✅ Gérer le cas `data.empty`
- ✅ Docstring complète avec Args/Returns

### 6.4 Configuration Pattern

Gestion centralisée dans `src/utils/config.py` :

```python
# Pattern de configuration
class Config:
    """Gestion centralisée de la configuration"""
    
    # Clés API (depuis .env.local)
    MY_API_KEY: str = os.getenv("MY_API_KEY", "")
    
    @classmethod
    def validate(cls) -> bool:
        """Valide que toutes les clés requises sont présentes"""
        required = [("MY_API_KEY", cls.MY_API_KEY)]
        missing = [name for name, value in required if not value]
        return len(missing) == 0
```

**Règles** :
- ✅ Variables d'environnement dans `.env.local` (gitignored)
- ✅ Valeurs par défaut = chaîne vide `""`
- ✅ Méthode `validate()` pour vérification au démarrage

---

## 7. Consistency Rules

### 7.1 Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| **Fichiers Python** | snake_case | `epic_1_dvf.py` |
| **Classes** | PascalCase | `SupabaseDataRetriever` |
| **Fonctions** | snake_case | `get_comparables()` |
| **Constants** | UPPER_SNAKE | `MAX_RETRIES = 3` |
| **Variables session** | snake_case | `st.session_state['bien_params']` |

### 7.2 Code Organization

| Rule | Description |
|------|-------------|
| **Imports** | stdlib → third-party → local (PEP 8) |
| **Type hints** | Obligatoires sur toutes les fonctions |
| **Docstrings** | Google style, minimum 3 lignes |
| **Logging** | `logger = logging.getLogger(__name__)` |

### 7.3 Error Handling

```python
# Pattern d'erreur obligatoire
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Contexte - Erreur: {e}")
    st.error(f"Une erreur s'est produite: {e}")
    return fallback_value  # Jamais raise dans UI
except Exception as e:
    logger.exception(f"Erreur inattendue: {e}")
    st.error("Une erreur inattendue s'est produite")
    return fallback_value
```

### 7.4 Logging Strategy

```python
# Niveaux de log
logger.debug(f"Variable debug: {value}")    # Développement uniquement
logger.info(f"[OK] Action réussie")         # Événements normaux
logger.warning(f"[WARN] Situation anormale") # Avertissements
logger.error(f"[ERROR] Échec opération: {e}") # Erreurs récupérables
logger.exception(f"Erreur critique")         # Avec stack trace
```

---

## 8. Data Architecture

### 8.1 Database Schema (Supabase)

**Schema**: `dvf_plus_2025_2`

| Table | Description | Records |
|-------|-------------|---------|
| `dvf_plus_mutation` | Transactions DVF+ | 137,517+ |
| `dvf_plus_adresse` | Adresses normalisées | - |
| `dvf_plus_adresse_local` | Liens mutation↔adresse | - |

**Index spatial**: GIST sur `geomlocmut` (Lambert 93 / EPSG:2154)

### 8.2 Data Models (Pydantic v2)

```python
# Modèle pour propriétés Perplexity
class PerplexityProperty(BaseModel):
    address: str
    price: Optional[float] = None
    surface: Optional[float] = None
    rooms: Optional[int] = None
    property_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    @field_validator("price")
    @classmethod
    def validate_price(cls, v):
        if v is not None and v < 0:
            raise ValueError("Le prix doit être positif")
        return v
```

### 8.3 Session State Structure

```python
# Structure bien_params (partagée entre EPICs)
st.session_state['bien_params'] = {
    'address': str,              # Adresse saisie
    'formatted_address': str,    # Adresse Google normalisée
    'latitude': float,           # Coordonnées WGS84
    'longitude': float,
    'city': str,                 # Ville extraite
    'postal_code': str,          # Code postal extrait
    'property_type': str,        # "Appartement" | "Maison"
    'surface': float,            # m²
    'rooms': int,                # Nombre de pièces
    'dpe': str,                  # A-G
    'terrain_size': float,       # m² (maisons uniquement)
    'vetuste_coef': float,       # 0-50%
    'environnement_coef': float, # -20% à +20%
    'loyer_mensuel': float,      # € (locatif uniquement)
}
```

---

## 9. API Contracts

### 9.1 Perplexity API

**Endpoint**: `https://api.perplexity.ai/chat/completions`  
**Model**: `sonar`  
**Timeout**: 90 secondes  
**Retries**: 3 avec backoff exponentiel

```python
# Request format
{
    "model": "sonar",
    "messages": [
        {"role": "system", "content": "Tu es un expert immobilier..."},
        {"role": "user", "content": "Recherche annonces {ville} {type}..."}
    ]
}

# Response parsing
# 1. JSON direct
# 2. JSON dans code block markdown ```json...```
# 3. Extraction regex fallback
```

### 9.2 Google Maps Geocoding

```python
# Usage via googlemaps library
result = gmaps.geocode(address)
# Returns: formatted_address, lat, lng, place_id
```

---

## 10. Security Architecture

| Aspect | Implementation | Status |
|--------|----------------|--------|
| **API Keys** | `.env.local` (gitignored) | ✅ |
| **Secrets Streamlit Cloud** | `secrets.toml` | À configurer |
| **SQL Injection** | SQLAlchemy parameterized queries | ✅ |
| **Input Validation** | Pydantic v2 validators | ✅ |
| **Config Validation** | `Config.validate()` au démarrage | ✅ |

---

## 11. Performance Considerations

| Aspect | Strategy | Target |
|--------|----------|--------|
| **Calcul par onglet** | Session state caching | < 3 secondes |
| **API Perplexity** | Retry + timeout 90s | < 10 secondes |
| **Geocoding** | Cache session state | < 1 seconde |
| **Requêtes PostGIS** | Index GIST + LIMIT | < 2 secondes |
| **Cartes Folium** | Clustering si > 100 markers | Prévu |

---

## 12. Deployment Architecture

### 12.1 Streamlit Cloud Deployment

```yaml
# .streamlit/config.toml
[server]
headless = true
port = 8501

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#1f77b4"
```

### 12.2 Secrets Configuration

```toml
# .streamlit/secrets.toml (Streamlit Cloud)
SUPABASE_URL = "..."
SUPABASE_DB_PASSWORD = "..."
GOOGLE_MAPS_API_KEY = "..."
PERPLEXITY_API_KEY = "..."
```

### 12.3 Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.10+ |
| pip | Latest |
| Git | Pour déploiement |

---

## 13. Development Environment

### 13.1 Prerequisites

```bash
# Python 3.10+
python --version  # Python 3.10.x ou supérieur

# Créer environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows
```

### 13.2 Setup Commands

```bash
# Installer dépendances
pip install -r requirements.txt

# Configurer environnement
cp .env.example .env.local
# Éditer .env.local avec vos clés API

# Lancer l'application
streamlit run main.py

# Lancer les tests
pytest tests/ -v
```

### 13.3 Environment Variables

```bash
# .env.local
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_DB_PASSWORD=xxx
GOOGLE_MAPS_API_KEY=xxx
PERPLEXITY_API_KEY=xxx
DEBUG=false
LOG_LEVEL=INFO
```

---

## 14. Testing Strategy

### 14.1 Test Structure

| Type | Framework | Scope | Files |
|------|-----------|-------|-------|
| **Unit** | pytest | Fonctions isolées | `tests/unit/` |
| **Integration** | pytest | Services + DB | `tests/integration/` |
| **E2E** | Manual | UI complète | Checklist manuelle |

### 14.2 Test Pattern (EPICs 3, 4, 5)

```python
# Pattern de test pour nouveaux EPICs
import pytest
from src.ui.epic_X_xxx import render

class TestEpicX:
    """Tests pour EPIC X"""
    
    def test_render_without_bien_params(self, mocker):
        """Vérifie le message d'info si bien_params absent"""
        mocker.patch('streamlit.session_state', {})
        # render() ne doit pas lever d'exception
        
    def test_calculation_logic(self):
        """Vérifie les calculs métier"""
        # Test des formules spécifiques à l'EPIC
        
    def test_error_handling(self):
        """Vérifie la gestion d'erreurs"""
        # Simuler erreurs API/DB
```

### 14.3 Coverage Targets

| EPIC | Target | Priority Tests |
|------|--------|----------------|
| EPIC 3 | 80% | Formule additionnelle, Perplexity prix zone |
| EPIC 4 | 80% | Formule locative, Perplexity taux rendement |
| EPIC 5 | 70% | Agrégation, Pondération 100%, Export PDF |

---

## 15. Architecture Decision Records (ADRs)

### ADR-001: Monolithique vs Microservices

**Décision**: Architecture monolithique modulaire  
**Raison**: Application single-user, complexité limitée, équipe réduite  
**Conséquence**: Déploiement simplifié sur Streamlit Cloud

### ADR-002: Streamlit vs Next.js

**Décision**: Streamlit (Python)  
**Raison**: Prototypage rapide, expertise Python existante, intégration data science  
**Conséquence**: UI moins personnalisable, mais développement 3x plus rapide

### ADR-003: Supabase vs Self-hosted PostgreSQL

**Décision**: Supabase hosted  
**Raison**: Données DVF+ déjà présentes, PostGIS inclus, backup automatique  
**Conséquence**: Dépendance externe, mais maintenance réduite

### ADR-004: Pattern Controller par EPIC

**Décision**: Un fichier controller par EPIC (`epic_X_*.py`)  
**Raison**: Séparation claire des responsabilités, facilite le développement parallèle  
**Conséquence**: Duplication potentielle, mitigée par composants réutilisables

### ADR-005: Session State pour partage inter-EPIC

**Décision**: `st.session_state['bien_params']` partagé  
**Raison**: Évite re-saisie, cohérence entre onglets  
**Conséquence**: Couplage via state global, acceptable pour app monolithique

---

## 16. Implementation Roadmap (EPICs 3, 4, 5)

### 16.1 EPIC 3: Méthode Additionnelle

**Fichiers à créer**:
- `src/ui/epic_3_additionnelle.py` (controller)

**Logique métier**:
```python
# Formule PRD Section 4.4
valeur_brute = (terrain_m2 * prix_m2_terrain) + (surface_m2 * cout_construction_m2)
valeur_ajustee = valeur_brute * (1 + coef_environnement) * (1 - coef_vetuste)
```

**Intégration Perplexity**:
- Recherche prix/m² terrain zone
- Recherche coût construction neuf zone

### 16.2 EPIC 4: Méthode Locative

**Fichiers à créer**:
- `src/ui/epic_4_locative.py` (controller)

**Logique métier**:
```python
# Formule PRD Section 4.5
loyer_annuel = loyer_mensuel * 12
valeur_bien = loyer_annuel / taux_rendement
```

**Intégration Perplexity**:
- Recherche taux rendement zone

### 16.3 EPIC 5: Synthèse & Pondération

**Fichiers à créer**:
- `src/ui/epic_5_synthese.py` (controller)

**Logique métier**:
```python
# Pondération PRD Section 4.6
# Maisons: 50% comparative + 30% concurrentielle + 20% additionnelle
# Appartements: 50% comparative + 30% concurrentielle + 20% locative

# Contrainte: sum(ponderations) == 100%
```

**Composants**:
- Sliders de pondération (contrainte 100%)
- Graphique comparatif horizontal
- Export PDF final

---

_Generated by BMAD Decision Architecture Workflow v1.0_  
_Date: 2025-11-28_  
_For: JB_






