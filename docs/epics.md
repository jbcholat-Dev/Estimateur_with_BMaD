# Estimateur-Immo - Epic Breakdown

**Author:** JB
**Date:** 2025-11-28
**Project Level:** Greenfield (BMAD Method)
**Target Scale:** Single-user MVP (10+ concurrent users planned)

---

## Overview

This document provides the complete epic and story breakdown for **Estimateur-Immo**, decomposing the requirements from the [PRD](./prd.md) and [Architecture](./architecture.md) into implementable stories.

**Living Document Notice:** This is the initial version created from PRD + Architecture. It will be updated after UX Design workflow (if UI changes needed) to add interaction details to stories.

---

## Functional Requirements Inventory

**FR1**: Users can input property details (address, type, surface, rooms, DPE, terrain size for houses)

**FR2**: System calculates similarity score against DVF+ comparables and displays top 30 results

**FR3**: System displays interactive map with color-coded markers based on similarity score

**FR4**: Users can view Street View integrated at marker click

**FR5**: Users can manually filter comparables (radius, years, similarity %)

**FR6**: Users can select checkbox on comparables and calculate aggregate metrics (median, price/m², boxplot)

**FR7**: System displays purchase power-adjusted price column based on interest rate

**FR8**: System integrates Perplexity API to scan current market listings (web properties)

**FR9**: System displays interactive map and filters for current market comparables (Perplexity results)

**FR10**: System calculates additional valuation method (terrain value + construction cost + adjustments)

**FR11**: System automatically searches for terrain price/m² and construction costs via Perplexity

**FR12**: System calculates rental income-based valuation (annual rent / yield rate)

**FR13**: System automatically searches for rental yield rate via Perplexity

**FR14**: System provides weighted aggregation of 4 methods with adjustable weights (100% constraint)

**FR15**: System displays comparative horizontal chart (sold vs active listings)

**FR16**: System can export results to PDF

**NFR1**: Calculate time per tab < 3 seconds

**NFR2**: Perplexity API response < 5 seconds

**NFR3**: Geocoding latency < 1 second

**NFR4**: Support 10+ concurrent users

**NFR5**: Maintain 56K+ DVF+ records indexed efficiently

---

## FR Coverage Map

| EPIC | Primary FRs | Supporting FRs | User Value Delivered |
|------|-----------|----------------|---------------------|
| **EPIC 1: Foundation** | Infrastructure setup | None | All subsequent EPICs enabled |
| **EPIC 2: DVF+ Comparables** | FR1-FR7 | NFR1, NFR3, NFR5 | Users can analyze sold properties with similarity scoring |
| **EPIC 3: Market Comparables** | FR8-FR9 | NFR2 | Users can see active market listings via web search |
| **EPIC 4: Valuation Methods** | FR10-FR13 | NFR2 | Users can calculate alternative valuations (construction, rental) |
| **EPIC 5: Synthesis** | FR14-FR16 | NFR1 | Users can combine valuations and export reports |

---

## Epic 1: Foundation - DVF+ Setup & Project Infrastructure

**Goal**: Establish foundation infrastructure enabling all subsequent EPICs: project structure, database connection, configuration management, core UI framework.

**User Value**: All subsequent EPICs depend on this foundation. No direct user value until EPIC 2 completes.

---

### Story 1.1: Project Setup & Repository Initialization

As a developer,
I want the project structure initialized with proper directory layout, configuration management, and CI/CD setup,
So that all subsequent development can follow consistent patterns and conventions.

**Acceptance Criteria:**

**Given** the project repository is created with initial commit
**When** I set up the project structure
**Then** I have:
- src/, tests/, docs/ directories with correct hierarchy (see Architecture section 3)
- requirements.txt with all core dependencies (streamlit>=1.28.0, sqlalchemy>=2.0.0, pydantic>=2.0.0, httpx>=0.24.0, pyproj>=3.6.0, folium, plotly, reportlab, etc.)
- .gitignore with sensitive files (.env.local, venv, __pycache__, .streamlit/secrets.toml)
- src/utils/config.py with Config class for centralized environment variable management (see Architecture section 6.4)
- logging configured at module level with logger = logging.getLogger(__name__) pattern
- .streamlit/config.toml for Streamlit configuration
- requirements.txt with pinned versions

**And** I can run `streamlit run main.py` without import errors

**And** I can run `pytest tests/ -v` to verify test infrastructure

**Prerequisites:** None (Foundation story - first to execute)

**Technical Notes:**
- Use PEP 8 style, type hints mandatory on all functions
- Config validation: Config.validate() called at app startup (abort if critical keys missing)
- Must support .env.local for local dev, secrets.toml for Streamlit Cloud deployment
- Architecture patterns documented in code comments (Controller, Service, Component patterns - see Architecture section 6)

---

### Story 1.2: Supabase PostgreSQL + PostGIS Connection

As a developer,
I want a persistent database connection to Supabase with PostGIS support,
So that I can query spatial DVF+ data efficiently across all EPICs.

**Acceptance Criteria:**

**Given** Supabase credentials are in .env.local (SUPABASE_URL, SUPABASE_DB_PASSWORD)
**When** I initialize the database connection at app startup
**Then** I can:
- Connect to PostgreSQL with psycopg2 and SQLAlchemy ORM (>=2.0.0)
- Query DVF+ tables: dvf_plus_mutation, dvf_plus_adresse, dvf_plus_adresse_local
- Execute spatial queries using GeoAlchemy2 (>=0.14.0) with PostGIS functions
- Convert coordinates from Lambert93 (EPSG:2154) → WGS84 (EPSG:4326) via pyproj

**And** connection errors are logged with helpful messages (e.g., "Cannot connect to Supabase: {error}")

**And** connection pooling is enabled (SQLAlchemy poolclass=QueuePool)

**And** 56K+ DVF+ records are queryable with GIST index on geomlocmut

**Prerequisites:** Story 1.1

**Technical Notes:**
- Use SQLAlchemy ORM with lazy-loaded session management
- PostGIS index on geomlocmut (GIST type) for efficient spatial queries
- Coordinate transformation: DVF+ stored in Lambert93 (EPSG:2154), convert to WGS84 (EPSG:4326) for Folium display
- Connection pooling: pool_size=5, max_overflow=10
- Timeout on queries: 30 seconds (log warnings for slow queries)

---

### Story 1.3: Main Streamlit App Entry Point with Tab Navigation

As a user,
I want a unified Streamlit application with 5 tabs for different valuation methods,
So that I can switch between methods seamlessly.

**Acceptance Criteria:**

**Given** I open the Streamlit app (streamlit run main.py)
**When** I view the interface
**Then** I see:
- 5 tabs with titles: "DVF+ Comparables" (EPIC 2), "Market Listings" (EPIC 3), "Additional Method" (EPIC 4), "Rental Method" (EPIC 4), "Synthesis" (EPIC 5)
- Session state persists bien_params (see Architecture section 8.3) across tab switches without re-initialization
- No hard-coded tab routes (dynamic tab loading from src/ui/epic_X_*.py modules via render() calls)
- App header shows current status (e.g., "Estimation Immobilier - Version 1.0")

**And** each tab loads without errors

**And** clicking between tabs preserves form state and previous inputs

**Prerequisites:** Story 1.2

**Technical Notes:**
- Use st.tabs() for tab layout (Streamlit >=1.28.0)
- Session state structure defined in Architecture section 8.3
- Each tab calls render() function from corresponding epic_X_*.py module (e.g., from src.ui.epic_2_dvf import render; render())
- Lazy loading: import epic modules only when tab is visible (reduce startup time)

---

### Story 1.4: Streamlit Session State Management & Shared bien_params

As a developer,
I want session state structured to share property parameters across EPICs,
So that users don't re-enter property details in each tab.

**Acceptance Criteria:**

**Given** a user enters property details in EPIC 2
**When** they switch to EPIC 3, 4, or 5
**Then** bien_params persists with all entered values (address, coords, type, surface, rooms, DPE, etc.)

**And** bien_params has complete structure:
```python
bien_params = {
    'address': str,              # Adresse saisie (user input)
    'formatted_address': str,    # Adresse Google normalisée
    'latitude': float,           # Coordonnées WGS84
    'longitude': float,
    'city': str,                 # Ville extraite
    'postal_code': str,          # Code postal extrait
    'property_type': str,        # "Appartement" | "Maison"
    'surface': float,            # m²
    'rooms': int,                # Nombre de pièces (1-20)
    'dpe': str,                  # A-G
    'terrain_size': float,       # m² (maisons uniquement, None for apartments)
    'vetuste_coef': float,       # 0-50% vétusté coefficient
    'environnement_coef': float, # -20% à +20% environnement coefficient
    'loyer_mensuel': float,      # € (locatif uniquement, None for houses)
}
```

**And** bien_params initialized to None on first load, EPICs check and show info message: "💡 Entrez les détails du bien dans l'onglet DVF+ d'abord"

**Prerequisites:** Story 1.3

**Technical Notes:**
- Session state initialized in main.py: if 'bien_params' not in st.session_state: st.session_state['bien_params'] = None
- All EPICs must check: if bien_params is None: st.info("💡 Entrez les détails du bien dans l'onglet DVF+ d'abord"); return
- bien_params stored as dict in session_state (not dataclass, for Streamlit serialization compatibility)
- Update bien_params only from EPIC 2 form (Story 2.1)

---

## Epic 2: Comparables Analysis (DVF+ - Sold Properties)

**Goal**: Enable users to analyze sold properties via DVF+ database with similarity scoring, interactive visualization, and metrics calculation.

**User Value**: Users can rapidly find and analyze comparable properties to establish market baseline valuations.

---

### Story 2.1: Property Input Form (Sidebar)

As Marie (agent immobilier),
I want to enter a property's details in a form,
So that the system can find similar comparables.

**Acceptance Criteria:**

**Given** I open the DVF+ tab
**When** I fill the sidebar form with: Address, Type (dropdown), Surface (number), Rooms (number), DPE (dropdown), Terrain Size (if House), Coefficients
**Then** form validates all inputs:
- Address: not empty, Google Geocoding lookup successful
- Surface: > 0 and < 1000 m²
- Rooms: integer, 1-20
- DPE: one of A, B, C, D, E, F, G
- Terrain Size: (if Maison) > 0 and < 100,000 m²
- Coefficients: Vetuste 0-50%, Environnement -20% to +20%

**And** error messages display inline (red text, specific error reason)

**And** clicking "Search" button:
- bien_params is populated and stored in st.session_state
- form disables and "Loading..." message shows
- system progresses to Story 2.2

**And** form state persists when switching tabs and returning

**Prerequisites:** Story 1.4

**Technical Notes:**
- Sidebar form using Streamlit st.sidebar
- Google Maps Geocoding via googlemaps library (API key from config)
- Pydantic model for validation (PropertyInput model with validators for each field)
- Form fields layout: Address (text_input), Type (selectbox), Surface (number_input), Rooms (slider 1-20), DPE (selectbox), Terrain Size (conditional, shown if property_type == "Maison")
- Coefficients section: Vetuste (slider 0-50), Environnement (slider -20 to +20)
- "Search" button calls function to update bien_params in session_state

---

### Story 2.2: Similarity Scoring Algorithm (DVF+ Comparables)

As the system,
I want to calculate similarity scores against DVF+ database,
So that top 30 comparables are ranked by relevance.

**Acceptance Criteria:**

**Given** bien_params is populated with property details
**When** I query DVF+ database
**Then** top 30 DVF+ comparables are retrieved based on:
- Spatial proximity: initial query within 10km radius (or user-configured), sorted by distance
- Similarity scoring applied to each candidate using criteria weights (see PRD Section 5.1)

**And** similarity score calculation (0-100%):
- Type: 15% weight (identical type = 100%, different = 0%)
- Surface: 15% (formula: 100 - min(100, |ΔSurface|/surface_target × 100))
- Location: 15% (same commune = 100%, 5km = 70%, 10km = 40%, >10km = 0%)
- Construction period: 10% (same = 100%, adjacent year = 60%, other = 30%)
- Rooms: 10% (identical = 100%, ±1 = 70%, ±2 = 40%)
- DPE: 10% (identical = 100%, ±1 letter = 70%, ±2 = 40%)
- Terrain size: 10% (for houses; maisons only)
- Recency: 15% (< 1 year = 100%, 1-2 yrs = 95%, 2-3 = 90%, 3-5 = 80%, > 5 = 60%)

**And** top 30 comparables sorted descending by similarity score

**And** results cached in st.session_state['dvf_comparables_df'] with columns: id, address, similarity_score, price, surface, rooms, dpe, distance_km, years_since_sale

**Prerequisites:** Story 2.1, Story 1.2

**Technical Notes:**
- Query: SELECT * FROM dvf_plus_mutation WHERE st_distance(geomlocmut, user_coords) < 10km LIMIT 200 (pre-filter)
- Scoring logic in src/estimation_algorithm.py function calculate_similarity_score(user_property, comparable) → float (0-100)
- Use numpy/pandas for vectorized calculations (test with 56K+ records)
- Performance target: < 3 seconds for top 30 ranking (cache query result, re-calculate scores if filters change)

---

### Story 2.3: Interactive Map with Color-Coded Markers

As Marie,
I want a Folium map showing DVF+ comparables with color coding,
So that I can visualize similarity geographically.

**Acceptance Criteria:**

**Given** I have results from Story 2.2
**When** I view the map in the DVF+ tab
**Then** map displays:
- Centered on user's property location (bien_params.latitude, bien_params.longitude)
- User's property shown as blue marker with label "Bien à estimer"
- Each comparable shown as marker colored by similarity score:
  - Green: >= 80% similarity (high confidence)
  - Yellow: 60-80% similarity (medium)
  - Red: < 60% similarity (lower confidence)
- Marker size proportional to price (larger = more expensive)
- Clicking marker shows popup with: address, price, surface, rooms, similarity %
- Map zoom level set to show all markers (fit bounds)
- Map is interactive (zoom, pan, drag enabled)

**And** map re-renders when filters change (Story 2.5)

**Prerequisites:** Story 2.3

**Technical Notes:**
- Use Folium (>=0.14.0) + streamlit-folium (>=0.15.0)
- Create folium.Map with center=[latitude, longitude], zoom_start=12
- Add folium.Marker for user property (blue icon)
- Add folium.CircleMarker for each comparable (color by similarity, radius by price scaled)
- Coordinates in WGS84 (EPSG:4326) for Folium display
- Use st.components.v1 or streamlit-folium for rendering

---

### Story 2.4: Street View Integration at Marker Click

As Marie,
I want to view Street View when I click a comparable marker,
So that I can visually assess the property.

**Acceptance Criteria:**

**Given** I click a marker on the map
**When** I select "View Street View" from popup or dedicated section
**Then** Google Street View displays the property location

**And** if Street View unavailable (rural area, no coverage):
- Show satellite view as fallback
- Display message: "Street View non disponible - Vue satellite affichée"
- Allow manual address entry for Perplexity search

**And** Street View viewer is interactive (rotate, zoom, pan)

**Prerequisites:** Story 2.3

**Technical Notes:**
- Google Maps API key required (Street View API)
- Embed Street View using HTML iframe with Google Maps embed URL
- Format: `https://www.google.com/maps/embed/v1/streetview?key={API_KEY}&location={lat},{lon}`
- Fallback: show satellite view or "No Street View available" message
- Size: embedded in Streamlit column, responsive

---

### Story 2.5: Manual Filtering (Radius, Years, Similarity %)

As Marie,
I want sliders to manually filter the 30 comparables,
So that I can adjust scope based on expertise.

**Acceptance Criteria:**

**Given** I have results displaying (top 30 comparables)
**When** I adjust filter sliders:
- Min Similarity (%): 0-100%, default 0%
- Radius (km): 1-20km, default 10km
- Years since sale: 1-10 years, default 10 years

**Then** in real-time:
- Table and map update immediately (no button click needed)
- Matching comparable count shows: "Showing 25 of 30 comparables"
- Results are re-filtered in-memory from cached DataFrame

**And** if no results match filters: show "Aucun comparable trouvé - ajustez les filtres"

**Prerequisites:** Story 2.2

**Technical Notes:**
- Use st.slider() for each filter (placed in sidebar or filter section)
- Store filter values in st.session_state (session_state['dvf_filters'] = {min_similarity, radius, years})
- Re-filter: comparables_df = cached_df[(cached_df.similarity >= min_sim) & (cached_df.distance <= radius) & (cached_df.years_since_sale <= years)]
- Use st.columns or st.session_state callbacks for real-time updates (on_change callback)

---

### Story 2.6: Comparable Selection & Aggregate Metrics

As Marie,
I want checkboxes to select comparables and see aggregate statistics,
So that I can calculate valuation based on selected properties.

**Acceptance Criteria:**

**Given** I have filtered comparables displaying (from Story 2.5)
**When** I check 5-7 comparable checkboxes
**Then** metrics display immediately below:
- Count: "5 comparables selected"
- Median price: €XXX,XXX
- Mean price: €XXX,XXX
- Price/m²: median and mean
- Price range: min - max
- Standard deviation
- Boxplot visualization showing price distribution

**And** selected comparable IDs stored in st.session_state['selected_comparables'] (list)

**And** metrics update in real-time as checkboxes are toggled

**Prerequisites:** Story 2.5

**Technical Notes:**
- Use st.checkbox for each comparable row (in table or sidebar)
- Calculate metrics on selected set: comparables_df[comparables_df['id'].isin(selected_ids)]
- Metrics: median(), mean(), min(), max(), std() from pandas
- Boxplot: use Plotly go.Box with title "Distribution des prix sélectionnés"
- Update session_state and re-render metrics on every checkbox toggle

---

### Story 2.7: Purchase Power Adjustment (Interest Rate)

As Marie,
I want comparable prices adjusted for current interest rates,
So that valuations account for market condition changes.

**Acceptance Criteria:**

**Given** I have comparables selected (from Story 2.6)
**When** I view the results table
**Then** I see column "Prix ajusté pouvoir d'achat" showing:
- Adjusted Price = Original Price × (Transaction Rate / Current Rate)

**And** current interest rate is:
- Configurable input field (default: 4.0%)
- Shows: "Taux actuel : XX%"
- Changing rate immediately updates all adjusted prices

**And** transaction rate for each comparable is retrieved from DVF+ data (rate at sale date)

**And** if rate unavailable: show "N/A" with tooltip explaining reason

**Prerequisites:** Story 2.6

**Technical Notes:**
- Adjusted price formula (PRD Section 5.2): Price_adj = Price_orig × (Rate_trans / Rate_current)
- Example: €500k sold at 1.2%, current 4% → €500k × (1.2 / 4) = €150k (equivalent purchasing power)
- Transaction rate: retrieved from DVF+ historical rate tables (or default to 2% if unavailable)
- Current rate: st.number_input("Taux actuel (%)", value=4.0, min_value=0.1, max_value=10.0, step=0.1)
- Calculation: price_adjusted = price * (rate_transaction / rate_current * 100) if rate_transaction else None

---

## Epic 3: Market Comparables (Perplexity - Active Listings)

**Goal**: Enable users to analyze current market listings via Perplexity API web search with geocoding and visualization.

**User Value**: Users can compare their property against active market listings to assess current pricing trends.

---

### Story 3.1: Perplexity API Integration (Web Property Scraping)

As the system,
I want to query Perplexity API to find active property listings,
So that Marie can see current market comparables.

**Acceptance Criteria:**

**Given** bien_params is populated with property details (address, city, property_type, surface range)
**When** I trigger Perplexity search (user clicks "Search Market Listings" or tab loads)
**Then** system calls Perplexity API with structured prompt:
- Prompt template: "Cherche annonces de {property_type}s à louer ou à vendre {city}, surface ~{surface}m², {rooms} pièces. Retourne liste avec adresse, prix, surface, pièces, URL source."
- Model: "sonar" (Perplexity recommendation for web search)
- Timeout: 90 seconds
- Retries: 3 with exponential backoff (1s, 2s, 4s)

**And** response parsing:
- Try JSON parsing first
- If fails, extract from markdown code block (```json...```)
- If fails, use regex fallback to extract structured data
- Each result should have: address, price, surface, rooms, url, source

**And** results cached in st.session_state['perplexity_listings'] (avoid duplicate API calls)

**And** error handling:
- If API fails: show "Recherche marché indisponible - Perplexity API error" + log full error
- If no results: show "Aucune annonce trouvée"
- If timeout: show "Recherche en cours... (peut prendre jusqu'à 90s)" with loading spinner

**Prerequisites:** Story 1.4, Story 1.2

**Technical Notes:**
- Use httpx (>=0.24.0) for async API calls: async with httpx.AsyncClient() as client: response = await client.post(...)
- Endpoint: https://api.perplexity.ai/chat/completions
- Request model:
```python
{
    "model": "sonar",
    "messages": [
        {"role": "system", "content": "Tu es un expert immobilier en France..."},
        {"role": "user", "content": prompt_template}
    ]
}
```
- Response parsing logic in src/perplexity_retriever.py (handle JSON, markdown, regex extraction)
- Cache key: f"{city}_{property_type}_{int(surface)}" to avoid duplicate queries

---

### Story 3.2: Geocoding Enrichment for Perplexity Results

As the system,
I want to geocode Perplexity results to get lat/lon coordinates,
So that they can be visualized on maps.

**Acceptance Criteria:**

**Given** I have Perplexity results with addresses (from Story 3.1)
**When** I enrich results with coordinates
**Then** for each listing:
- Call Google Maps Geocoding API with address
- Extract latitude, longitude, formatted_address from response
- Store coordinates in result: {address, price, surface, rooms, url, latitude, longitude}

**And** if geocoding fails for specific address:
- Log warning: "Geocoding failed for {address}"
- Mark result with latitude=None, longitude=None
- Continue with other results (don't break flow)

**And** geocoding results cached (same address = don't re-query):
- Cache key: normalized_address
- Cache duration: session lifetime

**And** fallback geocoding: if Google Maps fails, try API Adresse Etalab (free, French only)

**Prerequisites:** Story 3.1

**Technical Notes:**
- Google Maps Geocoding API: googlemaps library or httpx direct call
- Response format: {formatted_address, geometry: {location: {lat, lng}}, place_id}
- Cache: st.session_state['geocoding_cache'] = {normalized_address: (lat, lon)}
- Normalization: address.lower().strip() for cache matching
- Fallback: https://api-adresse.data.gouv.fr/search/?q={address}&limit=1

---

### Story 3.3: Market Comparables Map & Table

As Marie,
I want to see Perplexity results on a map and in a table,
So that I can browse current market listings.

**Acceptance Criteria:**

**Given** I have geocoded Perplexity results (from Story 3.2)
**When** I view the "Market Listings" tab
**Then** I see two sections:
1. **Table**: sortable DataFrame with columns:
   - Address
   - Price (€)
   - Surface (m²)
   - Rooms
   - Price/m² (calculated)
   - URL (clickable link)
   - Source (SeLoger, LeBonCoin, etc.)

2. **Map**: Folium map showing:
   - User's property as blue marker ("Bien à estimer")
   - Each listing as marker (different color from DVF+, e.g., purple for Perplexity)
   - Clicking marker shows popup with address, price, surface
   - Clicking "View Listing" opens URL in new tab

**And** table is sortable by any column (click header)

**And** table has filtering options (price range, rooms, surface range)

**Prerequisites:** Story 3.2

**Technical Notes:**
- Table: use st.dataframe(df, use_container_width=True) with built-in sorting
- URL column: use st.markdown(f"[View](URL)") for clickable links
- Map: Folium + streamlit-folium (similar to Story 2.3)
- Marker color for Perplexity: purple (#9333EA or similar)
- Calculations: price_per_m2 = price / surface

---

## Epic 4: Valuation Methods - Additional & Rental

**Goal**: Implement two additional valuation approaches: construction cost method (for houses) and rental income method (for apartments).

**User Value**: Users have alternative valuation perspectives to triangulate a defensible estimate.

---

### Story 4.1: Additional Valuation Method Form Input

As Marie,
I want to enter parameters for the additional valuation method (terrain value + construction cost),
So that the system can calculate an alternative valuation.

**Acceptance Criteria:**

**Given** I'm on the "Additional Method" tab (EPIC 4) and bien_params.property_type == "Maison"
**When** I view the form
**Then** I see input fields:
- Terrain Size (m²): number input, pre-filled if available from bien_params
- Note: "Les prix au m² et coûts de construction seront recherchés automatiquement via Perplexity"
- Vetuste Coefficient & Environment Coefficient: display as read-only (pre-filled from EPIC 2 form)
- Button: "Rechercher Prix Terrain & Coûts Construction"

**And** clicking button triggers Story 4.2 (Perplexity search)

**And** if property_type == "Appartement": form is hidden/disabled with message "Méthode additionnelle réservée aux maisons"

**Prerequisites:** Story 1.4, Story 2.1

**Technical Notes:**
- Conditional rendering: if bien_params.property_type != "Maison": st.info("..."); return
- Form fields: st.number_input("Surface terrain (m²)", value=bien_params.get('terrain_size', 0) or 0)
- Read-only display: st.write(f"Coefficient vétusté: {bien_params['vetuste_coef']}%")
- Button: st.button("Rechercher Prix Terrain & Coûts Construction", key="additional_search")

---

### Story 4.2: Perplexity Search for Terrain Prices & Construction Costs

As the system,
I want to automatically query Perplexity for zone-specific prices,
So that Story 4.1 can calculate valuation without manual research.

**Acceptance Criteria:**

**Given** I need terrain and construction prices for {city} (from bien_params.city)
**When** I trigger two parallel Perplexity queries
**Then** Query 1 (Terrain Price):
- Prompt: "Quel est le prix actuel d'un terrain constructible au m² à {city} ? Donne le prix moyen en €/m² pour 2025."
- Extract: numeric value (€/m²), e.g., "125€/m²" → 125.0

**And** Query 2 (Construction Cost):
- Prompt: "Quel est le coût de construction neuf au m² pour une maison à {city} en 2025 ?"
- Extract: numeric value (€/m²), e.g., "1500€/m²" → 1500.0

**And** if extraction fails for either:
- Log warning: "Could not extract terrain price from response"
- Apply fallback values: terrain_price = 100€/m², construction_cost = 1500€/m²
- Show in UI: "⚠️ Prix terrain estimé à {{fallback}} (zone non disponible)"

**And** results cached to avoid re-querying same city (cache key: {city}_terrain_price, {city}_construction_cost)

**And** cache duration: session lifetime (clear on app restart)

**And** results stored in st.session_state['additional_method_data'] = {terrain_price_per_m2: float, construction_cost_per_m2: float, date_retrieved: str}

**Prerequisites:** Story 4.1

**Technical Notes:**
- Use httpx.AsyncClient for parallel queries (faster than sequential)
- Extraction regex: `(\d+(?:,\d+)?)\s*€\s*/\s*m²` to match "125€/m²", "125 €/m²", "125,50€/m²"
- Cache structure: st.session_state['perplexity_cache_terrain'] = {city: (price, timestamp)}
- Fallback values (update based on market data): terrain = 100€/m², construction = 1500€/m²
- Timeout: 90 seconds per query
- On error: log full error, show warning, use fallback, don't crash

---

### Story 4.3: Additional Valuation Calculation (Terrain + Construction)

As Marie,
I want the system to calculate property value using construction method,
So that I have a third valuation perspective.

**Acceptance Criteria:**

**Given** I have terrain size, terrain price/m², construction cost/m², and coefficients (from Story 4.2)
**When** I click "Calculate"
**Then** system displays:
- **Gross Value**: (Terrain m² × Terrain €/m²) + (Surface habitable m² × Construction €/m²)
- **Adjusted Value**: Gross Value × (1 + Environment Coef %) × (1 - Vetuste Coef %)
- Example: Gross = 100,000 + 200,000 = 300,000€ → Adjusted = 300,000 × 1.05 × 0.95 = 298,875€

**And** result displayed as:
```
💰 Valuation par Méthode Additionnelle
Valeur brute: €300,000
Valeur ajustée: €298,875
(+5% environnement, -5% vétusté)
```

**And** result stored in st.session_state['additional_valuation'] = {gross_value: float, adjusted_value: float, terrain_price: float, construction_cost: float, calculation_date: str}

**And** all calculations rounded to nearest €100

**Prerequisites:** Story 4.2

**Technical Notes:**
- Formula: gross = (terrain_m2 * terrain_price) + (surface * construction_cost)
- Formula: adjusted = gross * (1 + env_coef / 100) * (1 - vetuste_coef / 100)
- Round: int(value / 100) * 100 (round to nearest €100)
- Store metadata: {gross_value, adjusted_value, terrain_price, construction_cost, terrain_m2, surface, env_coef, vetuste_coef, calculation_date}

---

### Story 4.4: Rental Yield Valuation Method Form

As Marie,
I want to enter rental income parameters for apartments,
So that I can calculate valuation via rental method.

**Acceptance Criteria:**

**Given** I'm on the "Additional Method" tab (EPIC 4) and bien_params.property_type == "Appartement"
**When** I view the form
**Then** I see input fields:
- Monthly Rental Value (€): number input with placeholder "Loyer mensuel estimé (€)"
- Default: bien_params['loyer_mensuel'] if available, else empty
- Note: "Le taux de rendement immobilier sera recherché automatiquement"
- Button: "Rechercher Taux de Rendement"

**And** clicking button triggers Story 4.5 (Perplexity search)

**And** if property_type == "Maison": form is hidden/disabled with message "Méthode locative réservée aux appartements"

**Prerequisites:** Story 1.4, Story 2.1

**Technical Notes:**
- Conditional rendering: if bien_params.property_type != "Appartement": st.info("..."); return
- Form fields: st.number_input("Loyer mensuel (€)", value=bien_params.get('loyer_mensuel', 0) or 0, min_value=0)
- Button: st.button("Rechercher Taux de Rendement", key="rental_search")

---

### Story 4.5: Perplexity Search for Rental Yield Rates

As the system,
I want to automatically query Perplexity for zone rental yield rates,
So that Story 4.4 can calculate rental valuation.

**Acceptance Criteria:**

**Given** I need rental yield % for {city}
**When** I trigger Perplexity query
**Then** Query (Rental Yield):
- Prompt: "Quel est le taux de rendement locatif immobilier moyen pour un appartement à {city} en 2025 ? (exprimé en %)"
- Extract: numeric percentage value, e.g., "4.5%" → 4.5

**And** if extraction fails:
- Log warning: "Could not extract rental yield from response"
- Apply fallback value: yield_rate = 4.5% (typical Chablais rate)
- Show in UI: "⚠️ Taux estimé à {{fallback}}% (zone non disponible)"

**And** result cached (cache key: {city}_rental_yield)

**And** cache duration: session lifetime

**And** result stored in st.session_state['rental_method_data'] = {rental_yield_percent: float, date_retrieved: str}

**Prerequisites:** Story 4.4

**Technical Notes:**
- Extraction regex: `(\d+(?:,\d+)?)\s*%` to match "4.5%", "4,5%", "5 %"
- Cache key: f"{city}_rental_yield"
- Fallback value: 4.5 (typical for Chablais/Annemasse region)
- Timeout: 90 seconds
- On error: log, show warning, use fallback, don't crash

---

### Story 4.6: Rental Yield Calculation

As Marie,
I want the system to calculate property value using rental method,
So that I have a valuation based on rental income.

**Acceptance Criteria:**

**Given** I have monthly rental value and rental yield % (from Story 4.5)
**When** I click "Calculate"
**Then** system displays:
- **Annual Rent**: Monthly Value × 12
- **Calculated Value**: Annual Rent / (Yield % / 100)
- Example: €800/month rental, 4.5% yield → €9,600 / 0.045 = €213,333

**And** result displayed as:
```
💰 Valuation par Méthode Locative
Loyer annuel: €9,600
Valeur estimée: €213,333
(Taux rendement: 4.5%)
```

**And** result stored in st.session_state['rental_valuation'] = {monthly_rent: float, annual_rent: float, yield_rate: float, value: float, calculation_date: str}

**And** all calculations rounded to nearest €100

**Prerequisites:** Story 4.5

**Technical Notes:**
- Formula: annual_rent = monthly_rent * 12
- Formula: value = annual_rent / (yield_rate / 100)
- Example: value = 9600 / 0.045 = 213,333.33 → round to 213,300€
- Store metadata: {monthly_rent, annual_rent, yield_rate, calculated_value, calculation_date}

---

## Epic 5: Valuation Synthesis & Weighted Aggregation

**Goal**: Aggregate all valuation methods with user-adjustable weighting and comprehensive PDF report export.

**User Value**: Users combine all perspectives into a defensible final estimate with documentation for client presentation.

---

### Story 5.1: Weighted Valuation Aggregation Form

As Marie,
I want to weight the 4 valuation methods and see the final combined valuation,
So that I can produce a defensible estimate incorporating all perspectives.

**Acceptance Criteria:**

**Given** I'm on the "Synthesis" tab (EPIC 5) and I have valuations from EPIC 2, 3, 4
**When** I view the form
**Then** I see:
- If bien_params.property_type == "Maison": sliders for DVF+ (%), Market (%), Additional (%), **Rental slider hidden**
  - Default weights: 50% DVF+, 30% Market, 20% Additional
  - Remaining weight: "Total: XX%" real-time display

- If bien_params.property_type == "Appartement": sliders for DVF+ (%), Market (%), Rental (%), **Additional slider hidden**
  - Default weights: 50% DVF+, 30% Market, 20% Rental
  - Remaining weight: "Total: XX%" real-time display

**And** each slider:
- Range: 0-100%, step 5%
- Realtime update of "Total: XX%"
- Warning if total ≠ 100%: "⚠️ Total must equal 100% to calculate"
- "Calculate Final Valuation" button disabled if total ≠ 100%

**And** if any method valuation is missing (None/not calculated):
- Show warning: "⚠️ Méthode XXX non disponible - continue avec les autres ?"
- Option to skip or retry method

**And** weights stored in st.session_state['valuation_weights']

**Prerequisites:** Story 2.6, Story 3.3, Story 4.3 or 4.6

**Technical Notes:**
- Use st.slider for each weight (min=0, max=100, step=5)
- Real-time sum calculation: total = sum(weight_values)
- Display warning if total != 100: st.warning("Total: " + total + "% ≠ 100%")
- Logic:
  - If property_type == "Maison": show dvf, market, additional sliders
  - If property_type == "Appartement": show dvf, market, rental sliders
- Disable button: st.button(..., disabled=(total != 100))

---

### Story 5.2: Weighted Valuation Calculation

As the system,
I want to calculate final valuation as weighted average,
So that Marie gets a comprehensive estimate.

**Acceptance Criteria:**

**Given** I have individual method valuations and weights (all = 100%)
**When** Marie clicks "Calculate Final Valuation"
**Then** system computes:
- Final Value = (DVF+ Value × DVF+ Weight %) + (Market Value × Market Weight %) + (Method3 Value × Weight %) / 100
- Example: (300,000 × 0.5) + (280,000 × 0.3) + (298,875 × 0.2) = 296,675€

**And** displays breakdown:
```
📊 Valuation Finale Pondérée
DVF+ Comparables:        €300,000   (50%)
Market Listings:         €280,000   (30%)
Méthode Additionnelle:   €298,875   (20%)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VALUATION FINALE:        €296,675
```

**And** if method value is None:
- Show warning: "⚠️ Méthode XXX non disponible - calculée sans cette méthode"
- Adjust calculation: Final = Σ(available_values × weights) / (sum of available weights)
- Example: only DVF+ (€300k, 50%) + Market (€280k, 30%) available → Final = (300k × 0.5 + 280k × 0.3) / 0.8 = 295,000€

**And** result stored in st.session_state['final_valuation'] = {dvf_value, market_value, method3_value, method4_value, dvf_weight, market_weight, weight3, weight4, final_value, calculation_date}

**And** all calculations rounded to nearest €100

**Prerequisites:** Story 5.1

**Technical Notes:**
- Formula: final = sum(value_i * weight_i) / 100 (if all weights sum to 100)
- If missing methods: final = sum(available_value_i * weight_i) / sum(available_weight_i)
- Storage: session_state['final_valuation'] = {individual_valuations, weights, final_value, calculation_date}
- Round: int(final_value / 100) * 100

---

### Story 5.3: Comparative Summary Dashboard

As Marie,
I want a visual dashboard showing all 4 valuations side-by-side,
So that I can compare and understand the final estimate.

**Acceptance Criteria:**

**Given** I have calculated final valuation (Story 5.2)
**When** I view the dashboard
**Then** I see:
- **Title**: "Comparaison des Méthodes d'Estimation"
- **Horizontal bar chart** (Plotly) showing:
  - DVF+ Comparables: bar colored blue
  - Market Listings: bar colored green
  - Additional/Rental Method: bar colored orange
  - Final Weighted Value: bar colored bold red (thicker/prominent)
- Each bar labeled with value (€XXX,XXX)
- X-axis: numeric range (auto-scaled from min to max with 10% padding)
- Y-axis: method names
- Interactive: hover shows exact value, click to copy value to clipboard

**And** below chart: summary text
```
Estimation Défensive: €296,675
Intervalle: €280,000 - €300,000
Écart-type: €8,900
```

**And** chart re-renders when weights change (Story 5.1) without recalculation needed

**Prerequisites:** Story 5.2

**Technical Notes:**
- Use Plotly (go.Figure() with go.Bar for horizontal bars)
- Colors: DVF+ = "#1f77b4" (blue), Market = "#2ca02c" (green), Method3 = "#ff7f0e" (orange), Final = "#d62728" (red)
- Horizontal bar: go.Bar(y=method_names, x=values, orientation='h')
- Summary stats: min(), max(), std() of valuations
- Interactive: Plotly auto-hover, click handling via custom Streamlit component if needed

---

### Story 5.4: Valuation Report PDF Export

As Marie,
I want to export a professional PDF report with all valuation details,
So that I can send to clients or archive the analysis.

**Acceptance Criteria:**

**Given** I have a complete valuation (or partial with available methods)
**When** I click "Export to PDF"
**Then** system generates PDF (using ReportLab >= 4.0.0) with sections:

1. **Header**:
   - Title: "Rapport d'Estimation Immobilière"
   - Date, property address, agent name (JB)

2. **Property Summary**:
   - Address, property type, surface, rooms, DPE
   - Terrain size (if house)
   - Coefficients applied (vetuste, environnement)

3. **Valuation Methods & Results**:
   - DVF+ Comparables: value, # of comparables, similarity average
   - Market Listings: value, # of listings, date of search
   - Additional/Rental Method: value, assumptions (terrain price, construction cost, or yield rate)
   - Final Weighted Valuation: value, weights breakdown

4. **Comparative Chart**:
   - Horizontal bar chart (from Story 5.3) embedded as image

5. **Methodology**:
   - Brief explanation of each method
   - Data sources and limitations
   - Disclaimer: "Valuation prepared {date}, recommendations valid for 30 days, human validation required"

6. **Footer**:
   - Page numbers, agent contact, copyright

**And** PDF downloads automatically with filename: `{formatted_address}_{date}_valuation_report.pdf`

**And** example: `123_Rue_Jean_Jaures_Annemasse_2025-11-28_valuation_report.pdf`

**Prerequisites:** Story 5.3

**Technical Notes:**
- Use ReportLab (>=4.0.0) for PDF generation
- Layout: A4 portrait (210mm × 297mm)
- Use reportlab.platypus for structured document layout
- Embed chart as image: convert Plotly to PNG (using plotly.io.write_image or similar)
- Font: Helvetica 12pt normal, 14pt headings, 10pt footer
- Professional styling: margins 1 inch, line spacing 1.5
- Filename: f"{address_slug}_{date.isoformat()}_valuation_report.pdf"

---

### Story 5.5: Methodology Documentation in PDF

As Marie,
I want the PDF to explain the methodology so I can justify the estimate to clients,
So that the report is comprehensive and professional.

**Acceptance Criteria:**

**Given** the PDF is being generated (Story 5.4)
**When** the Methodology section is added (1-2 pages after Comparative Chart)
**Then** it includes:

1. **Méthode Comparative (DVF+)**:
   - "Analyse des transactions passées similaires dans la zone"
   - "Basée sur {{count}} comparables avec similarité moyenne {{avg}}%"
   - "Critères de similitude: type, surface, localisation, année construction, DPE"

2. **Méthode Concurrentielle (Market)**:
   - "Analyse des annonces actuelles en ligne (SeLoger, LeBonCoin, etc.)"
   - "Basée sur {{count}} annonces actives"
   - "Recherche effectuée le {{date}}"

3. **Méthode Additionnelle (Maisons) / Locative (Appartements)**:
   - "Calcul basé sur [construction cost / rental income]"
   - "Données zone: prix terrain {{price}}/m², coûts construction {{cost}}/m²" (or yield rate)
   - "Date données: {{date}}"

4. **Pondération & Résultat Final**:
   - "Les 4 méthodes pondérées à {{weights}}"
   - "Valuation finale: €{{final}}"

5. **Sources & Limitations**:
   - "Données DVF+: {{count}} transactions, couverture Chablais/Annemasse"
   - "Données Perplexity: recherche web temps réel"
   - "Street View: disponibilité partielle zones rurales"
   - "Validation humaine requise - cet outil est une assistance décisionnelle"

6. **Disclaimer**:
   ```
   "Cette estimation a été préparée le {{date}} et reste valide pour 30 jours.
   L'utilisation de cet outil ne remplace pas l'expertise d'un professionnel immobilier.
   Les valuations peuvent varier selon les conditions de marché et les caractéristiques
   non-standard du bien."
   ```

**And** text is professional, clear, and understandable for real estate clients (not technical)

**Prerequisites:** Story 5.4

**Technical Notes:**
- Methodology section: 1-2 pages of formatted text
- Use st.session_state metadata to populate dynamic values (count, average, date)
- Professional tone: explain "why" each method matters, not just "what"
- Include limitations honestly (data age, sample size, etc.)
- Disclaimer template: use consistent language across all reports

---

## FR Coverage Matrix

| FR | Epic | Story | Status |
|----|------|-------|--------|
| FR1: Property input | EPIC 2 | 2.1 | ✅ |
| FR2: Similarity scoring | EPIC 2 | 2.2 | ✅ |
| FR3: Interactive map | EPIC 2 | 2.3 | ✅ |
| FR4: Street View | EPIC 2 | 2.4 | ✅ |
| FR5: Manual filters | EPIC 2 | 2.5 | ✅ |
| FR6: Selection & metrics | EPIC 2 | 2.6 | ✅ |
| FR7: Purchase power adj. | EPIC 2 | 2.7 | ✅ |
| FR8: Perplexity API | EPIC 3 | 3.1 | ✅ |
| FR9: Market map & table | EPIC 3 | 3.3 | ✅ |
| FR10: Additional method | EPIC 4 | 4.1-4.3 | 🚧 |
| FR11: Perplexity prices | EPIC 4 | 4.2 | 🚧 |
| FR12: Rental method | EPIC 4 | 4.4-4.6 | 🚧 |
| FR13: Perplexity yield | EPIC 4 | 4.5 | 🚧 |
| FR14: Weighted aggregation | EPIC 5 | 5.1-5.2 | 🚧 |
| FR15: Comparative chart | EPIC 5 | 5.3 | 🚧 |
| FR16: PDF export | EPIC 5 | 5.4-5.5 | 🚧 |
| NFR1: < 3s per tab | All | System | 🚧 |
| NFR2: < 5s API response | EPIC 3,4 | 3.1, 4.2, 4.5 | 🚧 |
| NFR3: < 1s geocoding | EPIC 3 | 3.2 | 🚧 |
| NFR4: 10+ concurrent | All | System | 🚧 |
| NFR5: 56K+ DVF+ records | EPIC 1,2 | 1.2, 2.2 | ✅ |

---

## Summary

**Total Stories**: 24 (4 in EPIC 1, 7 in EPIC 2, 3 in EPIC 3, 6 in EPIC 4, 5 in EPIC 5)

**Current Status**:
- ✅ EPIC 1 (Foundation): 4 stories defined - infrastructure ready
- ✅ EPIC 2 (DVF+ Comparables): 7 stories documented - code exists, tests needed
- ✅ EPIC 3 (Market Comparables): 3 stories documented - code exists, needs testing
- 🚧 EPIC 4 (Additional & Rental): 6 stories ready for implementation
- 🚧 EPIC 5 (Synthesis): 5 stories ready for implementation

**Remaining Effort**: ~26 story points (EPIC 4 + 5)

**Next Steps**:
1. ✅ This epic breakdown complete - stories ready for implementation
2. Code implementation (EPIC 4, 5) following Architecture patterns
3. Testing: pytest for unit/integration, manual E2E
4. Run `validate-tech-spec` workflow to verify completeness
5. Move to Phase 4: Sprint Planning (`sprint-planning` workflow)

---

_Generated by BMAD create-epics-and-stories workflow_
_Date: 2025-11-28_
_For: JB_
_Next: Update workflow status, then proceed to implementation or validation_
