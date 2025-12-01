# Story 4.5: Perplexity Search for Rental Yield Rates

Status: ready-for-dev

## Story

As the system,
I want to query Perplexity API to fetch rental yield rates for the zone,
So that users can estimate property valuation based on capitalized rental income.

## Acceptance Criteria

1. Clicking "Rechercher Taux de Rendement" button triggers Perplexity query
2. Query: "Quel est le taux de rendement locatif immobilier moyen pour un appartement à {city} ({postal_code}) en 2025 ?"
3. Extract numeric percentage value via regex: `(\d+(?:,\d+)?)\s*%?`
4. Extraction succeeds: numeric value extracted (e.g., "4.5" → 4.5)
5. Extraction fails: fallback value used (4.5%)
6. Cache results by key: `{city}_{postal_code}_rental_yield` (session lifetime)
7. If fallback used, show warning: "⚠️ Taux estimé (données zone non disponibles)"
8. Display fetched/fallback rate in UI; allow user manual override before calculation
9. Store results in `st.session_state['rental_method_data']` with timestamp

## Tasks / Subtasks

- [ ] Extend `src/perplexity_retriever.py` with new async method
  - [ ] Add method: `get_average_rental_yield(city: str, postal_code: str) → float`
  - [ ] Implement query: French prompt for rental yield (zone-specific)
  - [ ] Implement response parsing with 3-level fallback:
    - [ ] Pattern 1: Direct numeric extraction
    - [ ] Pattern 2: Extract from markdown code block
    - [ ] Pattern 3: Regex extraction `(\d+(?:,\d+)?)\s*%?`
  - [ ] Add caching with key format: `{city}_{postal_code}_rental_yield`
  - [ ] Return: float (percentage, e.g., 4.5 not 0.045)

- [ ] Update `src/ui/epic_4_rental.py` render_rental_method() function
  - [ ] Add button: "Rechercher Taux de Rendement"
  - [ ] Call `get_average_rental_yield(bien_params['city'], bien_params['postal_code'])`
  - [ ] Store results in session state: `st.session_state['rental_method_data']`
  - [ ] Display results with conditional warning if fallback used
  - [ ] Allow user to manually override rate before calculation

- [ ] Implement error handling & logging
  - [ ] Log API calls: `logger.info(f"[OK] Rental yield query: {city}_{postal_code}")`
  - [ ] Log extraction success: `logger.debug(f"Extracted rental yield: {rate}%")`
  - [ ] Log fallback usage: `logger.warning(f"[WARN] Using fallback rental yield for {city}")`
  - [ ] Log API failures: `logger.error(f"[ERROR] Perplexity API failed: {e}")`

- [ ] Write integration tests in `tests/integration/test_epic_4_rental_perplexity.py`
  - [ ] Test successful query execution
  - [ ] Test successful extraction (mock API responses)
  - [ ] Test extraction failure → fallback values
  - [ ] Test caching (cache hit on re-query same zone)
  - [ ] Test error handling (API timeout, malformed response)

- [ ] Verify session state storage
  - [ ] Confirm `rental_method_data` persists across tab switches
  - [ ] Confirm timestamp recorded correctly

## Dev Notes

**Architecture Alignment** [Source: docs/architecture.md#Section-5.3]:
- Extends existing `perplexity_retriever.py` Service (reuse, don't recreate)
- Follows async pattern: `async def get_average_rental_yield()`
- Implements Service Pattern: error handling, logging, fallback values

**Perplexity API Details** [Source: docs/architecture.md#Section-9.1]:
- Endpoint: `https://api.perplexity.ai/chat/completions`
- Model: `sonar`
- Timeout: 90 seconds
- Retry: 3 with exponential backoff (already implemented)

**Regex Patterns**:
- Percentage extraction: `(\d+(?:,\d+)?)\s*%?` matches "4.5%", "4,5%", "5 %", "4.5"
- Fallback: 4.5 (typical Chablais/Annemasse rate)

**Caching Strategy**:
- Key: `f"{city}_{postal_code}_rental_yield"`
- Duration: session lifetime
- No expiration needed for v1.0

**Testing Strategy** [Source: docs/architecture.md#Section-14]:
- Unit: Regex extraction, fallback logic
- Integration: Mock Perplexity API responses
- Coverage target: 90%

### Project Structure Notes

- File modified: `src/perplexity_retriever.py` (add new method)
- File modified: `src/ui/epic_4_rental.py` (call new method)
- Reuse pattern from existing Perplexity methods

### References

- [Architecture: Perplexity API Contract](docs/architecture.md#Section-9.1)
- [Architecture: Service Pattern](docs/architecture.md#Section-6.2)
- [EPIC 4 Tech Spec: Story 4.5](docs/sprint-artifacts/tech-spec-epic-4.md#Story-45)
- [epics.md: Story 4.5 Details](docs/epics.md#Story-45)
- [Legacy: PLAN_IMPL_EPIC4 Perplexity Integration](docs/docs_legacy/Specs/EPIC_004_Methode_Locative/PLAN_IMPL_EPIC4.md)

## Dev Agent Record

### Context Reference

- [4-5-perplexity-search-rental-yield-rates.context.xml](4-5-perplexity-search-rental-yield-rates.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.5
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~3-4 hours (API integration + error handling + tests)
