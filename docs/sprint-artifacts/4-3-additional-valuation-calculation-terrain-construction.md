# Story 4.3: Additional Valuation Calculation (Terrain + Construction)

Status: ready-for-dev

## Story

As Marie (real estate agent),
I want the system to calculate property value using construction method,
So that I have a third valuation perspective based on terrain + construction costs + adjustments.

## Acceptance Criteria

1. Button "Calculer" triggers calculation with collected form data
2. Formula: `Gross = (terrain_m2 × terrain_price_per_m2) + (surface_habitable_m2 × construction_cost_per_m2)`
3. Formula: `Adjusted = Gross × (1 + environnement_coef/100) × (1 - vetuste_coef/100)`
4. All values rounded to nearest €100
5. Display results with breakdown:
   - Gross Value: €XXX,XXX
   - Adjusted Value: €XXX,XXX
   - Breakdown notation: "(+X% environnement, -X% vétusté)"
6. Results stored in `st.session_state['additional_valuation']` with metadata
7. Show explainer tooltip with formulas
8. No calculation if required data missing (show error message)

## Tasks / Subtasks

- [ ] Create `src/estimation_methods/additional_method.py` module
  - [ ] Define function: `calculate_additional_valuation(terrain_m2, surface_habitable_m2, terrain_price, construction_cost, vetuste_coef, environnement_coef) → dict`
  - [ ] Implement formula: `gross = (terrain_m2 * terrain_price) + (surface * construction_cost)`
  - [ ] Implement formula: `adjusted = gross * (1 + env_coef/100) * (1 - vetuste_coef/100)`
  - [ ] Round all values: `int(value / 100) * 100`
  - [ ] Return dict with: gross_value, adjusted_value, terrain_cost, construction_cost, calculation_date

- [ ] Update `src/ui/epic_4_rental.py` render_additional_method() function
  - [ ] Add button: "Calculer"
  - [ ] Validate required data present:
    - [ ] `bien_params['surface']` (surface habitable)
    - [ ] `additional_method_data['terrain_price_per_m2']`
    - [ ] `additional_method_data['construction_cost_per_m2']`
    - [ ] User-entered terrain_size
    - [ ] `bien_params['vetuste_coef']`, `bien_params['environnement_coef']`
  - [ ] Call calculation function
  - [ ] Store results in `st.session_state['additional_valuation']`
  - [ ] Display results using `st.metric()` with breakdown
  - [ ] Add info box with formula explanation

- [ ] Implement result display UI
  - [ ] Show metrics in columns: Gross Value, Adjusted Value
  - [ ] Show breakdown: "+X% environnement, -X% vétusté"
  - [ ] Use Streamlit `st.info()` with formula tooltip
  - [ ] Format: "💰 Valuation par Méthode Additionnelle\nValeur brute: €XXX,XXX\nValeur ajustée: €XXX,XXX"

- [ ] Add logging throughout calculation
  - [ ] Log calculation start: `logger.debug(f"Calculating additional valuation")`
  - [ ] Log results: `logger.info(f"[OK] Additional valuation: €{adjusted_value}")`
  - [ ] Log formula application: `logger.debug(f"Applied coefficients: env={env_coef}%, vetuste={vetuste_coef}%")`

- [ ] Write unit tests in `tests/unit/test_additional_method.py`
  - [ ] Test formula correctness with known values
  - [ ] Test €100 rounding
  - [ ] Test coefficient application
  - [ ] Test edge cases (0 terrain, negative coefficients, large values)
  - [ ] Coverage target: 100%

- [ ] Verify session state storage
  - [ ] Confirm results persist for EPIC 5 access

## Dev Notes

**Formula Verification** [Source: epics.md#Story-4.3]:
```
Example: Terrain 1000m² @ 100€/m², Surface 150m² @ 1500€/m², +5% env, -10% vetuste
Gross = (1000 × 100) + (150 × 1500) = 100,000 + 225,000 = 325,000€
Adjusted = 325,000 × 1.05 × 0.90 = 306,375€ → round to 306,400€
```

**Component Dependencies**:
- Uses `bien_params` from session state (surface, coefficients)
- Uses `additional_method_data` from Story 4.2 (prices)
- Stores to `session_state['additional_valuation']` for Story 5.1 access

**Error Handling**:
- If any required field missing: show `st.error()` message and return early
- Logging all error paths

**Testing Strategy** [Source: docs/architecture.md#Section-14]:
- Unit: Test calculation module in isolation with pytest
- Integration: Test UI integration with session state
- Coverage target: 100% (critical calculation)

### Project Structure Notes

- New file: `src/estimation_methods/additional_method.py`
- Follows naming: `src/estimation_methods/{method_name}.py`
- Aligns with existing `src/estimation_algorithm.py` pattern

### References

- [Architecture: Service Pattern](docs/architecture.md#Section-6.2)
- [EPIC 4 Tech Spec: Story 4.3](docs/sprint-artifacts/tech-spec-epic-4.md#Story-43)
- [epics.md: Story 4.3 Details](docs/epics.md#Story-43)
- [PRD: Section 4.4 - Formula](docs/prd.md#Section-44)
- [Legacy: US-10 Formula](docs/docs_legacy/Specs/EPIC_003_Methode_Additionnelle/US_010_Methode_Additionnelle.md)

## Dev Agent Record

### Context Reference

- [4-3-additional-valuation-calculation-terrain-construction.context.xml](4-3-additional-valuation-calculation-terrain-construction.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.3
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~2-3 hours (calculation logic + UI display + tests)
