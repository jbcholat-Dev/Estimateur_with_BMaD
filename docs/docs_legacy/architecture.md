# Architecture Documentation

## Executive Summary
Estimation-immo-1 is a **Monolithic Data-Centric Web Application** built with **Streamlit** (Frontend) and **Python** (Backend Logic), utilizing **Supabase** (PostgreSQL/PostGIS) as the persistence layer. It is designed for real-time real estate estimation using geospatial data analysis.

## Architecture Pattern
**Layered Monolith**:
1.  **Presentation Layer (Streamlit)**: Handles user interaction, state management, and visualization.
2.  **Business Logic Layer (Python)**: Implements estimation algorithms, scoring logic, and data processing.
3.  **Data Access Layer (Supabase Client)**: Manages database connections and executes SQL/PostGIS queries.
4.  **Persistence Layer (Supabase)**: Stores transaction data (DVF+) and handles spatial indexing.

## Technology Stack

- **Frontend/App Framework**: Streamlit
- **Language**: Python 3.10+
- **Database**: Supabase (PostgreSQL 15+ with PostGIS)
- **ORM/Data Access**: `supabase-py`, `sqlalchemy`, raw SQL for spatial queries
- **Geospatial**: `folium`, `geopy`, `googlemaps`
- **Data Science**: `pandas`, `numpy`

## Data Architecture
The application relies on a relational database with strong geospatial capabilities.
- **Source Data**: DVF+ (Demande de Valeurs Foncières) from Cerema.
- **Key Tables**:
    - `dvf_plus_mutation`: Transaction details (price, date).
    - `dvf_plus_adresse`: Address information.
    - `dvf_plus_adresse_local`: Property details (surface, rooms).
- **Spatial Indexing**: PostGIS is used to perform efficient "radius searches" (e.g., find all sales within 500m).

## Component Overview
- **`main.py`**: The navigation shell.
- **`Epic 1 (DVF)`**: The primary module for finding comparables.
    - **`ComparableFinder`**: Logic to search and filter properties.
    - **`EstimationEngine`**: Logic to calculate value ranges.
- **`Streamlit Components`**:
    - `MapViewer`: Encapsulates Folium map logic.
    - `ComparablesTable`: Encapsulates AgGrid/DataFrame display logic.

## Integration Architecture
The application integrates with external services:
- **Supabase**: via REST API (using `supabase-py` client).
- **Google Maps API**: for geocoding addresses.
- **Perplexity API** (Planned): for market analysis.

## Deployment Architecture
- **Current**: Local execution (`streamlit run`).
- **Target**: Cloud hosting (e.g., Streamlit Cloud, Vercel, or Docker container).
- **Environment**: Managed via `.env` file.

## Testing Strategy
- **Unit Tests**: `pytest` for algorithmic logic.
- **Integration Tests**: Testing data retrieval and database queries.
- **End-to-End**: Manual testing of the Streamlit UI.
