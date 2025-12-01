# Story 4.2: Perplexity Search for Terrain Prices & Construction Costs

Status: ready-for-dev

## Story

As the system,
I want to query Perplexity API to fetch terrain prices and construction costs for the zone,
So that users can see market-aligned values for the additional valuation calculation.

## Acceptance Criteria

1. Clicking "Rechercher Prix Terrain & Coûts Construction" button triggers Perplexity queries
2. Two parallel queries execute:
   - Query 1: "Quel est le prix actuel d'un terrain constructible au m² à {city} ?" → Extract €/m²
   - Query 2: "Quel est le coût de construction neuf au m² pour une maison à {city} en 2025 ?" → Extract €/m²
3. Extraction succeeds: numeric values extracted via regex `(\d+(?:,\d+)?)\s*€?\s*/?m²?`
4. Extraction fails: fallback values used (terrain=100€/m², construction=1500€/m²)
5. Cache results by key: `{city}_terrain_price`, `{city}_construction_cost` (session lifetime)
6. If fallback used, show warning: "⚠️ Prix estimés (données zone non disponibles)"
7. Display fetched/fallback prices in UI; allow user manual override before calculation
8. Store results in `st.session_state['additional_method_data']` with timestamp

## Tasks / Subtasks

- [ ] Extend `src/perplexity_retriever.py` with new async methods
  - [ ] Add method: `get_terrain_construction_prices(city: str, postal_code: str) → dict`
  - [ ] Execute two parallel httpx calls using `asyncio.gather()`
  - [ ] Implement response parsing with 3-level fallback:
    - [ ] Pattern 1: Direct JSON parsing
    - [ ] Pattern 2: Extract from markdown code block
    - [ ] Pattern 3: Regex extraction `(\d+(?:,\d+)?)\s*€`
  - [ ] Add caching with key format: `{city}_{postal_code}_terrain_construction`
  - [ ] Return dict: `{'terrain_price_per_m2': float, 'construction_cost_per_m2': float, 'source': str}`

- [ ] Update `src/ui/epic_4_rental.py` render_additional_method() function
  - [ ] Add button: "Rechercher Prix Terrain & Coûts Construction"
  - [ ] Call `get_terrain_construction_prices(bien_params['city'], bien_params['postal_code'])`
  - [ ] Store results in session state: `st.session_state['additional_method_data']`
  - [ ] Display results with conditional warning if fallback used
  - [ ] Allow user to manually override prices before calculation

- [ ] Implement error handling & logging
  - [ ] Log API calls: `logger.info(f"[OK] Terrain price query: {city}")`
  - [ ] Log extraction success: `logger.debug(f"Extracted terrain price: {price}€/m²")`
  - [ ] Log fallback usage: `logger.warning(f"[WARN] Using fallback terrain price for {city}")`
  - [ ] Log API failures: `logger.error(f"[ERROR] Perplexity API failed: {e}")`

- [ ] Write integration tests in `tests/integration/test_epic_4_perplexity.py`
  - [ ] Test parallel query execution
  - [ ] Test successful extraction (mock API responses)
  - [ ] Test extraction failure → fallback values
  - [ ] Test caching (cache hit on re-query same zone)
  - [ ] Test error handling (API timeout, malformed response)

- [ ] Verify session state storage
  - [ ] Confirm `additional_method_data` persists across tab switches
  - [ ] Confirm timestamp recorded correctly

## Dev Notes

**Architecture Alignment** [Source: docs/architecture.md#Section-5.3]:
- Extends existing `perplexity_retriever.py` Service (reuse, don't recreate)
- Follows async pattern: `async def get_terrain_construction_prices()`
- Uses `httpx.AsyncClient` for parallel queries
- Implements Service Pattern: error handling, logging, fallback values

**Perplexity API Details** [Source: docs/architecture.md#Section-9.1]:
- Endpoint: `https://api.perplexity.ai/chat/completions`
- Model: `sonar`
- Timeout: 90 seconds
- Retry: 3 with exponential backoff (already implemented in perplexity_retriever)

**Regex Patterns**:
- Terrain/Construction price: `(\d+(?:,\d+)?)\s*€?\s*/?m²?` matches "125€/m²", "125 €/m²", "125,50€/m²"
- Fallback: terrain=100, construction=1500

**Caching Strategy**:
- Key: `f"{city}_{postal_code}_terrain_construction"`
- Duration: session lifetime (cleared on app restart)
- No expiration needed for v1.0

**Testing Strategy** [Source: docs/architecture.md#Section-14]:
- Unit: Regex extraction, fallback logic
- Integration: Mock Perplexity API responses
- Coverage target: 90%

### Project Structure Notes

- File modified: `src/perplexity_retriever.py` (add new methods)
- File modified: `src/ui/epic_4_rental.py` (call new methods)
- Reuse pattern from `src/perplexity_retriever.py::get_listings()` for API structure

### References

- [Architecture: Perplexity API Contract](docs/architecture.md#Section-9.1)
- [Architecture: Service Pattern](docs/architecture.md#Section-6.2)
- [EPIC 4 Tech Spec: Story 4.2](docs/sprint-artifacts/tech-spec-epic-4.md#Story-42)
- [epics.md: Story 4.2 Details](docs/epics.md#Story-42)
- [Legacy: PLAN_IMPL_EPIC3 Perplexity Integration](docs/docs_legacy/Specs/EPIC_003_Methode_Additionnelle/PLAN_IMPL_EPIC3.md)

## Dev Agent Record

### Context Reference

- [4-2-perplexity-search-terrain-prices-construction-costs.context.xml](4-2-perplexity-search-terrain-prices-construction-costs.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.2
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~3-4 hours (API integration + error handling + tests)
