# Epic Technical Specification: Valuation Methods - Additional & Rental (EPIC 4)

Date: 2025-11-28
Author: JB
Epic ID: 4
Status: Draft

---

## Overview

**EPIC 4** implements two complementary valuation methods for property estimation:

1. **Additional Valuation Method (Maisons)**: Estimates house value based on terrain value plus construction costs plus adjustments
2. **Rental Yield Method (Appartements)**: Estimates apartment value based on capitalized rental income

These methods provide alternative perspectives to triangulate a defensible property valuation. EPIC 4 integrates with the existing DVF+ comparables (EPIC 1) and market comparables (EPIC 2) to give users multiple estimation approaches unified in EPIC 5 (Synthesis).

**Scope**: ~11 story points (6 stories across 2 sub-methods)
**Dependencies**: EPIC 1 (bien_params), EPIC 2 (existing Perplexity infrastructure), Architecture patterns

---

## Objectives and Scope

### In Scope

- **Story 4.1**: Additional valuation form input (terrain size, auto-populated coefficients)
- **Story 4.2**: Perplexity API queries for terrain prices and construction costs
- **Story 4.3**: Additional valuation calculation and display
- **Story 4.4**: Rental yield form input (monthly rent, fees, auto-populated from EPIC 2)
- **Story 4.5**: Perplexity API query for rental yield rates by zone
- **Story 4.6**: Rental yield calculation and display
- Conditional UI rendering (method only visible for relevant property types)
- Integration with session state (`bien_params`) for data sharing
- Caching of Perplexity results to minimize API calls

### Out of Scope

- Adjustments beyond vetuste and environnement coefficients
- Multi-year historical yield analysis
- Real-time rental market updates beyond single Perplexity call
- Tenant/occupancy risk models
- Lease analysis beyond annual rent

---

## System Architecture Alignment

### Architecture Decision Records

| ADR | Decision | Impact on EPIC 4 |
|-----|----------|------------------|
| **ADR-004: Pattern Controller per EPIC** | One controller file per EPIC (`epic_4_locative.py`) | Implements pattern in `src/ui/epic_4_rental.py` |
| **ADR-005: Session State for inter-EPIC sharing** | `st.session_state['bien_params']` shared across EPICs | Retrieves property_type, surface, rooms, coefficients |
| **Monolithic Modular Architecture** | Services layer + Controllers + Reusable components | Uses `perplexity_retriever` service (existing) |

### Component Dependencies

```
EPIC 4 Controller
├── perplexity_retriever.py (existing service)
│   ├── get_average_rental_yield(city, postal_code) → float
│   └── get_terrain_construction_prices(city, postal_code) → dict
├── streamlit_components/
│   ├── form_input.py (reused for property data)
│   └── dashboard_metrics.py (for results display)
└── utils/
    └── config.py (for API keys, fallback values)
```

### Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    EPIC 4: Rental Method                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Read bien_params from session_state                      │
│     (property_type, city, postal_code, surface, rooms)       │
│                                                              │
│  2. Conditional Rendering:                                   │
│     - If property_type == "Appartement" → show rental form   │
│     - If property_type == "Maison" → show additional form    │
│                                                              │
│  3. Form Collection:                                         │
│     a) Rental: monthly_rent, charges, taxes, other_fees      │
│     b) Additional: terrain_size (pre-filled if Maison)      │
│                                                              │
│  4. Perplexity Query:                                        │
│     → get_average_rental_yield(city, postal_code)           │
│     → get_terrain_construction_prices(city, postal_code)    │
│                                                              │
│  5. Calculation:                                             │
│     a) Rental: value = annual_rent / (yield_rate / 100)     │
│     b) Additional: value = terrain + construction + adjust   │
│                                                              │
│  6. Store in session_state:                                  │
│     {'rental_valuation': {...}, 'additional_valuation': {}} │
│                                                              │
│  7. Display Results:                                         │
│     - Metrics (brut, net, adjustments)                       │
│     - Comparative chart (Plotly)                             │
│     - Explainer tooltip                                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Detailed Design

### Services and Modules

#### 4.1 Perplexity Retriever Extensions

**File**: `src/perplexity_retriever.py` (extend existing)

**New Methods**:

| Method | Signature | Returns | Usage |
|--------|-----------|---------|-------|
| `get_average_rental_yield` | `async get_average_rental_yield(city: str, postal_code: str) → float` | Percentage (4.5, 5.0, etc.) | EPIC 4.5 - Retrieves zone rental yield |
| `get_terrain_construction_prices` | `async get_terrain_construction_prices(city: str, postal_code: str) → dict` | `{'terrain_price_per_m2': float, 'construction_cost_per_m2': float}` | EPIC 4.2 - Retrieves zone prices |

**Prompts**:

```python
# Rental Yield Query
prompt_yield = f"""
Quel est le taux de rendement locatif immobilier moyen pour un appartement à {city} ({postal_code}) en 2025 ?
Retourne uniquement le taux en pourcentage (exemple: 4.5)
"""

# Terrain Price Query
prompt_terrain = f"""
Quel est le prix actuel d'un terrain constructible au m² à {city} en 2025 ?
Donne le prix moyen en €/m² (exemple: 125)
"""

# Construction Cost Query
prompt_construction = f"""
Quel est le coût de construction neuf au m² pour une maison à {city} en 2025 ?
Donne le coût moyen en €/m² (exemple: 1500)
"""
```

**Response Parsing**:
- Extraction regex: `(\d+(?:,\d+)?)\s*€?\s*/?m²?` for prices
- Extraction regex: `(\d+(?:,\d+)?)\s*%?` for yield rates
- Fallback values: terrain=100€/m², construction=1500€/m², yield=4.5%

**Caching Strategy**:
```python
# Cache key format: f"{city}_{postal_code}_rental_yield"
# Cache key format: f"{city}_{postal_code}_terrain_construction"
# Duration: session lifetime (cleared on app restart)
```

#### 4.2 Additional Valuation Module

**New File**: `src/estimation_methods/additional_method.py`

```python
def calculate_additional_valuation(
    terrain_m2: float,
    surface_habitable_m2: float,
    terrain_price_per_m2: float,
    construction_cost_per_m2: float,
    vetuste_coefficient: float,      # 0-50%
    environnement_coefficient: float  # -20% to +20%
) -> dict:
    """
    Calculate property value using construction cost method.

    Formula:
    - Gross Value = (Terrain m² × Terrain €/m²) + (Surface habitable × Const cost €/m²)
    - Adjusted Value = Gross × (1 + Env Coef %) × (1 - Vetuste Coef %)

    Returns:
        dict with gross_value, adjusted_value, terrain_cost, construction_cost, etc.
    """
    # Implementation follows legacy spec (Section 5.3 in old US-11)
```

#### 4.3 Rental Yield Module

**New File**: `src/estimation_methods/rental_method.py`

```python
def calculate_rental_valuation(
    monthly_rent: float,
    charges_annual: float,
    tax_fonciere_annual: float,
    other_fees_annual: float,
    rental_yield_rate: float  # as percentage (4.5, not 0.045)
) -> dict:
    """
    Calculate property value using capitalized rental income method.

    Formula:
    - Annual Rent = Monthly Rent × 12
    - Valuation = Annual Rent / (Yield % / 100)
    - Comparative indicators vs zone average

    Returns:
        dict with annual_rent, net_rent, valuation, yield_rate, indicators
    """
    # Implementation follows legacy spec (Section 4 in old US-11)
```

### Data Models and Contracts

#### 4.1 Session State Extensions

```python
# Additional to existing bien_params
st.session_state['additional_method_data'] = {
    'terrain_price_per_m2': float,
    'construction_cost_per_m2': float,
    'date_retrieved': str,  # ISO format
    'source': str,  # "perplexity" or "fallback"
}

st.session_state['additional_valuation'] = {
    'terrain_m2': float,
    'surface_habitable_m2': float,
    'terrain_cost': float,
    'construction_cost': float,
    'gross_value': float,
    'adjusted_value': float,
    'vetuste_coefficient': float,
    'environnement_coefficient': float,
    'calculation_date': str,  # ISO format
}

st.session_state['rental_method_data'] = {
    'rental_yield_percent': float,
    'date_retrieved': str,  # ISO format
    'source': str,  # "perplexity" or "fallback"
}

st.session_state['rental_valuation'] = {
    'monthly_rent': float,
    'annual_rent': float,
    'charges_annual': float,
    'tax_fonciere_annual': float,
    'other_fees_annual': float,
    'net_annual_rent': float,
    'rental_yield_rate': float,
    'calculated_value': float,
    'calculation_date': str,  # ISO format
}
```

#### 4.2 Pydantic Models

```python
from pydantic import BaseModel, Field, validator

class AdditionalMethodInput(BaseModel):
    """Input for additional valuation method (houses)"""
    terrain_size_m2: float = Field(gt=0, le=100000)
    terrain_price_per_m2: float = Field(gt=0, le=10000)
    construction_cost_per_m2: float = Field(gt=0, le=5000)
    vetuste_coefficient: float = Field(ge=0, le=50)
    environnement_coefficient: float = Field(ge=-20, le=20)

class RentalMethodInput(BaseModel):
    """Input for rental yield valuation method (apartments)"""
    monthly_rent: float = Field(ge=0, le=100000)
    charges_annual: float = Field(ge=0, le=50000)
    tax_fonciere_annual: float = Field(ge=0, le=50000)
    other_fees_annual: float = Field(ge=0, le=50000)
    rental_yield_rate: float = Field(gt=0, lt=100)
```

### APIs and Interfaces

#### 4.1 Additional Valuation API

**Endpoint**: `src/ui/epic_4_rental.py::render_additional_method()`

```python
def render_additional_method(bien_params: dict) -> None:
    """
    Render additional valuation method UI for houses.

    Flow:
    1. Display terrain size form (pre-filled from bien_params if available)
    2. Button: "Rechercher Prix Terrain & Coûts Construction"
    3. Call get_terrain_construction_prices() via perplexity_retriever
    4. Display fetched prices with fallback warning if applicable
    5. Calculate button: "Calculer Valuation"
    6. Display results with breakdown
    """
```

**Return Type**: None (renders Streamlit components, stores in session_state)

#### 4.2 Rental Valuation API

**Endpoint**: `src/ui/epic_4_rental.py::render_rental_method()`

```python
def render_rental_method(bien_params: dict) -> None:
    """
    Render rental yield valuation method UI for apartments.

    Flow:
    1. Display rental inputs form (loyer_mensuel, charges, taxes, other_fees)
    2. Pre-fill loyer_mensuel if available from bien_params
    3. Button: "Rechercher Taux de Rendement"
    4. Call get_average_rental_yield() via perplexity_retriever
    5. Display fetched rate with fallback warning if applicable
    6. Calculate button: "Calculer Valuation"
    7. Display results with comparison to zone average
    """
```

**Return Type**: None (renders Streamlit components, stores in session_state)

### Workflows and Sequencing

#### Story 4.1 - 4.3: Additional Method Flow

```
User enters "Maison" in EPIC 1 form
        ↓
[EPIC 4] Additional Method tab enabled
        ↓
[4.1] Display form: Terrain Size (pre-filled from bien_params)
        ↓
User enters terrain size (or accepts pre-filled)
        ↓
User clicks "Rechercher Prix Terrain & Coûts Construction"
        ↓
[4.2] Perplexity API queries:
    - Terrain price/m² for city
    - Construction cost/m² for city
    - Results cached (session state)
        ↓
[4.2] Display fetched prices (or fallback)
    - If Perplexity fails → use fallback values
    - Show warning: "⚠️ Prix estimés (données zone non disponibles)"
        ↓
User reviews prices and clicks "Calculer Valuation"
        ↓
[4.3] Calculate:
    Gross = (terrain_m2 × terrain_price) + (surface × construction_cost)
    Adjusted = Gross × (1 + env_coef/100) × (1 - vetuste_coef/100)
        ↓
[4.3] Display results with metrics and explainer
        ↓
Store in session_state['additional_valuation']
```

#### Story 4.4 - 4.6: Rental Method Flow

```
User enters "Appartement" in EPIC 1 form
        ↓
[EPIC 4] Rental Method tab enabled
        ↓
[4.4] Display form: Loyer Mensuel, Charges, Taxes, Other Fees
        - Pre-fill Loyer Mensuel if in bien_params
        - Show read-only coefficients from EPIC 2
        ↓
User enters rental inputs
        ↓
User clicks "Rechercher Taux de Rendement"
        ↓
[4.5] Perplexity API query:
    - Rental yield rate (%) for city
    - Result cached (session state)
        ↓
[4.5] Display fetched rate (or fallback)
    - If Perplexity fails → use fallback (4.5%)
    - Show warning: "⚠️ Taux estimé (données zone non disponibles)"
        ↓
User reviews rate and clicks "Calculer Valuation"
        ↓
[4.6] Calculate:
    Annual Rent = Monthly Rent × 12
    Valuation = Annual Rent / (Yield Rate / 100)
        ↓
[4.6] Display results with comparative metrics
        ↓
Store in session_state['rental_valuation']
```

---

## Non-Functional Requirements

### Performance

| Requirement | Target | Strategy |
|-------------|--------|----------|
| Terrain/Construction price query latency | < 5 seconds | Perplexity timeout 90s, cache zone-level results |
| Rental yield query latency | < 5 seconds | Perplexity timeout 90s, cache zone-level results |
| Calculation time | < 100ms | In-memory Python calculations |
| Additional form render | < 500ms | Pre-filled from session_state |
| Rental form render | < 500ms | Pre-filled from session_state |

### Security

| Aspect | Implementation |
|--------|----------------|
| **Input Validation** | Pydantic models with field validators (gt/lt/ge/le) |
| **API Key Protection** | PERPLEXITY_API_KEY in .env.local (gitignored) |
| **Secrets on Streamlit Cloud** | Store in `secrets.toml` |
| **SQL Injection** | N/A (no direct DB queries in EPIC 4) |

### Reliability/Availability

| Requirement | Strategy |
|-------------|----------|
| API Perplexity failure | Fallback values (terrain=100€/m², construction=1500€/m², yield=4.5%) |
| Network timeout | Retry logic with exponential backoff (already in perplexity_retriever) |
| Graceful degradation | Show warning, use fallback, allow manual override |
| User can edit prices before calc | Allow override of fetched/fallback prices in UI |

### Observability

| Signal | Implementation |
|--------|----------------|
| API call logs | `logger.info(f"[OK] Terrain price query: {city}_{postal_code}")` |
| API failures | `logger.error(f"[ERROR] Perplexity API failed: {e}")` |
| Fallback usage | `logger.warning(f"[WARN] Using fallback terrain price for {city}")` |
| Calculation timing | `logger.debug(f"Additional valuation calc took {elapsed}ms")` |
| Session state changes | `logger.debug(f"Stored additional_valuation in session_state")` |

---

## Dependencies and Integrations

### External Dependencies

| Dependency | Version | Usage | License |
|------------|---------|-------|---------|
| streamlit | ≥1.28.0 | UI framework | Apache 2.0 |
| pydantic | ≥2.0.0 | Input validation | MIT |
| httpx | ≥0.24.0 | Async HTTP (Perplexity API) | Apache 2.0 |
| plotly | ≥5.0.0 | Graphical results | MIT |
| pandas | ≥1.5.0 | Data manipulation | BSD-3 |

### Internal Dependencies

| Module | Location | Usage |
|--------|----------|-------|
| `perplexity_retriever` | `src/perplexity_retriever.py` | API calls for prices/rates |
| `supabase_data_retriever` | `src/supabase_data_retriever.py` | (fallback: optional zone data lookup) |
| `estimation_algorithm` | `src/estimation_algorithm.py` | (future: scoring adjustments) |
| `config` | `src/utils/config.py` | API key management |

### Integration Points

```
┌──────────────────────────────────────────────────┐
│          EPIC 4 Integration Diagram              │
├──────────────────────────────────────────────────┤
│                                                  │
│  main.py (EPIC 4 tab registration)               │
│      ↓                                            │
│  epic_4_rental.py (Controller)                   │
│      ↓                                            │
│  perplexity_retriever.py (Service)               │
│      ↓                                            │
│  Perplexity API                                  │
│                                                  │
│  Session State (bien_params)                     │
│      ← property_type, surface, coefficients      │
│      → additional_valuation, rental_valuation    │
│                                                  │
└──────────────────────────────────────────────────┘
```

---

## Acceptance Criteria (Authoritative)

### Story 4.1: Additional Valuation Method Form Input

- [ ] Form renders ONLY if `bien_params.property_type == "Maison"`
- [ ] Form includes:
  - Terrain Size (m²): number input, pre-filled if available
  - Note: "Prix terrain et coûts construction recherchés automatiquement"
  - Vetuste Coefficient: read-only (from EPIC 2)
  - Environnement Coefficient: read-only (from EPIC 2)
  - Button: "Rechercher Prix Terrain & Coûts Construction"
- [ ] If property_type != "Maison": show info "Méthode additionnelle réservée aux maisons"
- [ ] Form persists across tab switches (session state)

### Story 4.2: Perplexity Search for Terrain Prices & Construction Costs

- [ ] Button triggers two parallel Perplexity queries
- [ ] Query 1: Terrain price/m² for `bien_params.city`
  - Extract numeric value (€/m²)
  - Cache result (key: `{city}_terrain_price`)
- [ ] Query 2: Construction cost/m² for `bien_params.city`
  - Extract numeric value (€/m²)
  - Cache result (key: `{city}_construction_cost`)
- [ ] If extraction fails: log warning, use fallback (terrain=100, construction=1500)
- [ ] Show warning if fallback used: "⚠️ Prix estimés (données zone non disponibles)"
- [ ] Display fetched/fallback prices in UI
- [ ] Allow user to manually override prices before calculation
- [ ] Results stored in `st.session_state['additional_method_data']`

### Story 4.3: Additional Valuation Calculation

- [ ] Button "Calculer" triggers calculation
- [ ] Formula: `Gross = (terrain_m2 × terrain_price) + (surface × construction_cost)`
- [ ] Formula: `Adjusted = Gross × (1 + env_coef/100) × (1 - vetuste_coef/100)`
- [ ] Display results:
  - Gross Value: €XXX,XXX
  - Adjusted Value: €XXX,XXX
  - Breakdown: (+X% environnement, -X% vétusté)
- [ ] All values rounded to nearest €100
- [ ] Results stored in `st.session_state['additional_valuation']`
- [ ] Show explainer tooltip with formulas

### Story 4.4: Rental Yield Valuation Method Form

- [ ] Form renders ONLY if `bien_params.property_type == "Appartement"`
- [ ] Form includes:
  - Monthly Rental Value (€): number input
  - Pre-filled if `bien_params['loyer_mensuel']` available
  - Charges Annual (€): number input, default 0
  - Tax Foncière Annual (€): number input, default 0
  - Other Fees Annual (€): number input, default 0
  - Note: "Taux rendement recherché automatiquement"
  - Button: "Rechercher Taux de Rendement"
- [ ] If property_type != "Appartement": show info "Méthode locative réservée aux appartements"
- [ ] Form persists across tab switches

### Story 4.5: Perplexity Search for Rental Yield Rates

- [ ] Button triggers Perplexity query
- [ ] Query: "Taux rendement locatif moyen {city} {postal_code} 2025?"
- [ ] Extract numeric percentage value
- [ ] Cache result (key: `{city}_{postal_code}_rental_yield`)
- [ ] If extraction fails: log warning, use fallback (4.5%)
- [ ] Show warning if fallback used: "⚠️ Taux estimé (données zone non disponibles)"
- [ ] Display fetched/fallback rate in UI
- [ ] Allow user to manually override rate before calculation
- [ ] Result stored in `st.session_state['rental_method_data']`

### Story 4.6: Rental Yield Calculation

- [ ] Button "Calculer" triggers calculation
- [ ] Formula: `Annual Rent = Monthly Rent × 12`
- [ ] Formula: `Net Annual Rent = Annual Rent - (Charges + Tax + Other Fees)`
- [ ] Formula: `Valuation = Annual Rent / (Yield Rate / 100)`
- [ ] Display results:
  - Annual Rent: €XXX,XXX
  - Net Annual Rent: €XXX,XXX
  - Calculated Valuation: €XXX,XXX
  - Yield Rate: X.XX%
- [ ] Show comparison to zone average (Bon/Moyen/Faible indicator)
- [ ] All values rounded to nearest €100
- [ ] Results stored in `st.session_state['rental_valuation']`
- [ ] Show explainer tooltip with formulas

---

## Traceability Mapping

| AC ID | PRD Section | Story | Component(s) | Test Idea |
|-------|-------------|-------|--------------|-----------|
| AC-4.1.1 | 4.5 Form | 4.1 | epic_4_rental.py::render_additional_method() | Verify form renders only for Maison |
| AC-4.1.2 | 4.5 Form | 4.1 | epic_4_rental.py::render_additional_method() | Verify Maison-only message for apartments |
| AC-4.2.1 | 4.5 Perplexity | 4.2 | perplexity_retriever.py::get_terrain_construction_prices() | Verify parallel queries |
| AC-4.2.2 | 4.5 Perplexity | 4.2 | perplexity_retriever.py (cache) | Verify cache hit on re-query |
| AC-4.2.3 | 4.5 Fallback | 4.2 | perplexity_retriever.py (error handling) | Test fallback on API failure |
| AC-4.3.1 | 4.4 Calc | 4.3 | estimation_methods/additional_method.py::calculate_additional_valuation() | Verify formula correctness |
| AC-4.3.2 | 4.4 Rounding | 4.3 | estimation_methods/additional_method.py | Verify €100 rounding |
| AC-4.4.1 | 4.5 Form | 4.4 | epic_4_rental.py::render_rental_method() | Verify form renders only for Appartement |
| AC-4.5.1 | 4.5 Perplexity | 4.5 | perplexity_retriever.py::get_average_rental_yield() | Verify query and extraction |
| AC-4.6.1 | 4.5 Calc | 4.6 | estimation_methods/rental_method.py::calculate_rental_valuation() | Verify formula correctness |
| AC-4.6.2 | 4.5 Display | 4.6 | epic_4_rental.py::render_rental_method() | Verify UI displays all results |

---

## Risks, Assumptions, Open Questions

### Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Perplexity API downtime | Low | High | Fallback values stored locally, allow manual override |
| Poor quality extraction (prices/rates) | Medium | Medium | Regex fallback patterns, manual override, logging |
| Zone data outdated (Perplexity crawls old data) | Medium | Low | Show date_retrieved with warning, quarterly refresh |
| Construction cost inflation rapid changes | Medium | Low | Quarterly Perplexity refreshes, monitoring |
| User enters unrealistic values | Low | Low | Input validation (Pydantic field constraints) |
| Database connectivity for fallback lookup | Very Low | Low | Fallback hardcoded values, no DB query required |

### Assumptions

- Perplexity API will successfully extract numeric values from responses (with regex fallback)
- Zone-level data (terrain prices, rental yields) varies predictably by city/postal_code
- User will manually validate/override prices if fallback values used
- `bien_params` will always be present in session_state before rendering EPIC 4 tabs
- Coefficients from EPIC 2 (vetuste, environnement) are already validated

### Open Questions

1. **Quarterly Refresh Strategy**: Should we periodically force re-query of zone data even with caching?
   - *Recommendation*: Add optional "Refresh Data" button in UI, auto-refresh on app restart

2. **Multi-Story Rental**: Should rental method support multi-unit rentals or just single?
   - *Recommendation*: Single unit only (v1.0), multi-unit in v2.0

3. **Lease Details Beyond Rent**: Should we capture lease type, remaining term, etc?
   - *Recommendation*: Out of scope (v1.0), add in v2.0

4. **International Zone Support**: Will Perplexity queries work for other regions?
   - *Recommendation*: Currently optimized for Chablais/Annemasse, document limitation

5. **User Manual Override After Perplexity**: Should we allow editing prices after fetch?
   - *Recommendation*: YES - allow user to correct data before calculation

---

## Test Strategy Summary

### Unit Tests (`tests/unit/`)

```python
# test_rental_method.py
def test_calculate_rental_valuation_basic():
    """Verify formula: valuation = annual_rent / (yield / 100)"""
    result = calculate_rental_valuation(
        monthly_rent=1000,
        charges_annual=1200,
        tax_fonciere_annual=800,
        other_fees_annual=500,
        rental_yield_rate=4.5
    )
    assert result['calculated_value'] == 266_700  # 12000 / 0.045 = 266,666.67 → 266,700

def test_calculate_additional_valuation_formula():
    """Verify formula: gross = (terrain × price) + (surface × cost)"""
    result = calculate_additional_valuation(
        terrain_m2=1000,
        surface_habitable_m2=150,
        terrain_price_per_m2=100,
        construction_cost_per_m2=1500,
        vetuste_coefficient=10,
        environnement_coefficient=5
    )
    # Gross = (1000 × 100) + (150 × 1500) = 100,000 + 225,000 = 325,000
    # Adjusted = 325,000 × 1.05 × 0.90 = 306,375
    assert result['adjusted_value'] == 306_400  # Rounded to €100

def test_perplexity_rental_yield_extraction():
    """Verify numeric extraction from Perplexity response"""
    response = "Le taux moyen est 4.5% pour cette zone"
    rate = extract_percentage(response)
    assert rate == 4.5

def test_perplexity_terrain_price_extraction():
    """Verify numeric extraction from Perplexity response"""
    response = "Le prix terrain est de 125€/m² en moyenne"
    price = extract_price_per_m2(response)
    assert price == 125.0
```

### Integration Tests (`tests/integration/`)

```python
def test_epic4_additional_workflow():
    """Test complete additional valuation workflow"""
    # 1. Setup bien_params for house
    # 2. Mock Perplexity API responses
    # 3. Call render_additional_method()
    # 4. Verify form renders
    # 5. Simulate button clicks
    # 6. Verify results stored in session_state

def test_epic4_rental_workflow():
    """Test complete rental valuation workflow"""
    # 1. Setup bien_params for apartment
    # 2. Mock Perplexity API responses
    # 3. Call render_rental_method()
    # 4. Verify form renders
    # 5. Simulate button clicks
    # 6. Verify results stored in session_state

def test_epic4_fallback_values():
    """Test fallback values when Perplexity fails"""
    # Mock Perplexity to fail
    # Verify fallback values used
    # Verify warning displayed
```

### E2E Tests (Manual Checklist)

- [ ] Navigate to EPIC 4 tab with apartment property (EPIC 1)
- [ ] Verify rental form renders
- [ ] Enter rental amount, confirm pre-fill works
- [ ] Click "Rechercher Taux de Rendement"
- [ ] Verify rate populated or fallback shown
- [ ] Override rate to custom value
- [ ] Click "Calculer"
- [ ] Verify results display with correct formula
- [ ] Verify results saved in session_state
- [ ] Switch to EPIC 5, verify rental_valuation accessible

- [ ] Navigate to EPIC 4 tab with house property (EPIC 1)
- [ ] Verify additional method form renders
- [ ] Verify rental form hidden
- [ ] Enter terrain size
- [ ] Click "Rechercher Prix Terrain & Coûts Construction"
- [ ] Verify prices populated or fallback shown
- [ ] Click "Calculer"
- [ ] Verify results display with correct formula
- [ ] Verify results saved in session_state

### Test Coverage Targets

| Component | Target | Priority |
|-----------|--------|----------|
| `calculation_additional_valuation()` | 100% | Critical |
| `calculate_rental_valuation()` | 100% | Critical |
| Perplexity extraction regex | 95% | High |
| Session state storage/retrieval | 90% | High |
| UI conditional rendering | 85% | Medium |
| Error handling (fallbacks) | 80% | Medium |

---

## Implementation Notes

### Stories Ordering

Recommended implementation order:
1. **Story 4.1 + 4.4**: Forms (parallel work possible)
2. **Story 4.2 + 4.5**: Perplexity integration (parallel work possible)
3. **Story 4.3 + 4.6**: Calculations (parallel work possible)
4. **Integration & Testing**: E2E validation

### Key Implementation Details

- **Session State Key Naming**: Follow pattern `{method}_valuation` and `{method}_method_data`
- **Cache Strategy**: Use function decorator `@st.cache_data` for Perplexity results
- **Error Logging**: Always log API failures with full context for debugging
- **UI Consistency**: Match styling/layout of EPIC 1 & 2 (same colors, metric layouts, etc.)
- **Fallback Values**: Clearly documented in code comments with source/rationale

---

_Generated by BMAD create-epic-tech-context workflow_
_Date: 2025-11-28_
_For: JB_
_Next: Create draft user stories, then proceed to implementation or validation_
