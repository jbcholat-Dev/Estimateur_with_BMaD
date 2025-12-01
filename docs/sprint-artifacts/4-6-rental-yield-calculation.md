# Story 4.6: Rental Yield Calculation

Status: ready-for-dev

## Story

As Marie (real estate agent),
I want the system to calculate property value using rental method,
So that I have a valuation based on capitalized rental income and zone yield rates.

## Acceptance Criteria

1. Button "Calculer" triggers calculation with collected form data
2. Formula: `Annual Rent = Monthly Rent × 12`
3. Formula: `Net Annual Rent = Annual Rent - (Charges + Tax Foncière + Other Fees)`
4. Formula: `Valuation = Annual Rent / (Yield Rate / 100)`
5. All values rounded to nearest €100
6. Display results with breakdown:
   - Annual Rent: €XXX,XXX
   - Net Annual Rent: €XXX,XXX
   - Calculated Valuation: €XXX,XXX
   - Yield Rate: X.XX%
7. Show comparison to zone average (Bon/Moyen/Faible indicator)
8. Results stored in `st.session_state['rental_valuation']` with metadata
9. Show explainer tooltip with formulas
10. No calculation if required data missing (show error message)

## Tasks / Subtasks

- [ ] Create `src/estimation_methods/rental_method.py` module
  - [ ] Define function: `calculate_rental_valuation(monthly_rent, charges_annual, tax_fonciere_annual, other_fees_annual, rental_yield_rate) → dict`
  - [ ] Implement formula: `annual_rent = monthly_rent * 12`
  - [ ] Implement formula: `net_annual_rent = annual_rent - (charges + tax_fonciere + other_fees)`
  - [ ] Implement formula: `valuation = annual_rent / (rental_yield_rate / 100)`
  - [ ] Round all values: `int(value / 100) * 100`
  - [ ] Calculate comparative indicator:
    - [ ] Compare valuation yield vs zone average
    - [ ] Return indicator: "Bon" (>zone+0.5%), "Moyen" (±0.5%), "Faible" (<zone-0.5%)
  - [ ] Return dict with: annual_rent, net_annual_rent, calculated_value, yield_rate, indicator, calculation_date

- [ ] Update `src/ui/epic_4_rental.py` render_rental_method() function
  - [ ] Add button: "Calculer"
  - [ ] Validate required data present:
    - [ ] All rental form inputs (loyer_mensuel, charges, taxes, other_fees)
    - [ ] `rental_method_data['rental_yield_percent']` (from Story 4.5)
  - [ ] Call calculation function
  - [ ] Store results in `st.session_state['rental_valuation']`
  - [ ] Display results using `st.metric()` with indicator
  - [ ] Add info box with formula explanation

- [ ] Implement result display UI
  - [ ] Show metrics in columns: Annual Rent, Net Annual Rent, Valuation, Yield Rate
  - [ ] Show comparative indicator with color coding:
    - [ ] Green: "Bon" (better than zone average)
    - [ ] Orange: "Moyen" (near zone average)
    - [ ] Red: "Faible" (worse than zone average)
  - [ ] Use Streamlit `st.info()` with formula tooltip
  - [ ] Format: "💰 Valuation par Méthode Locative\nLoyer annuel: €XXX,XXX\nValeur estimée: €XXX,XXX\n(Taux rendement: X.XX%)"

- [ ] Add logging throughout calculation
  - [ ] Log calculation start: `logger.debug(f"Calculating rental valuation")`
  - [ ] Log results: `logger.info(f"[OK] Rental valuation: €{valuation}")`
  - [ ] Log comparison: `logger.debug(f"Comparative indicator: {indicator}")`

- [ ] Write unit tests in `tests/unit/test_rental_method.py`
  - [ ] Test formula correctness with known values
  - [ ] Test €100 rounding
  - [ ] Test net rent calculation (with and without fees)
  - [ ] Test comparative indicator calculation
  - [ ] Test edge cases (0 rent, all fees, large values)
  - [ ] Coverage target: 100%

- [ ] Verify session state storage
  - [ ] Confirm results persist for EPIC 5 access

## Dev Notes

**Formula Verification** [Source: epics.md#Story-4.6]:
```
Example: €800/month, €1200 charges, €800 tax, €500 other fees, 4.5% yield
Annual Rent = 800 × 12 = €9,600
Net Annual Rent = 9,600 - (1,200 + 800 + 500) = €6,900
Valuation = 9,600 / (4.5 / 100) = 9,600 / 0.045 = €213,333 → round to €213,300

Comparative: If zone average is 4.5%, valuation yield matches zone → "Moyen"
```

**Component Dependencies**:
- Uses `bien_params['surface']`, `bien_params['property_type']` (validation)
- Uses `rental_method_data['rental_yield_percent']` from Story 4.5 (rate)
- Stores to `session_state['rental_valuation']` for Story 5.1 access

**Error Handling**:
- If any required field missing: show `st.error()` message and return early
- Logging all error paths

**Testing Strategy** [Source: docs/architecture.md#Section-14]:
- Unit: Test calculation module in isolation with pytest
- Integration: Test UI integration with session state
- Coverage target: 100% (critical calculation)

**Comparative Indicator Logic**:
- Zone average yield for Chablais/Annemasse: ~4.5%
- Bon: valuation_yield >= (zone_yield + 0.5%)
- Moyen: zone_yield - 0.5% < valuation_yield < zone_yield + 0.5%
- Faible: valuation_yield <= (zone_yield - 0.5%)

### Project Structure Notes

- New file: `src/estimation_methods/rental_method.py`
- Follows naming: `src/estimation_methods/{method_name}.py`
- Aligns with existing `src/estimation_algorithm.py` pattern

### References

- [Architecture: Service Pattern](docs/architecture.md#Section-6.2)
- [EPIC 4 Tech Spec: Story 4.6](docs/sprint-artifacts/tech-spec-epic-4.md#Story-46)
- [epics.md: Story 4.6 Details](docs/epics.md#Story-46)
- [PRD: Section 4.5 - Formula](docs/prd.md#Section-45)
- [Legacy: US-11 Formula & Comparison](docs/docs_legacy/Specs/EPIC_004_Methode_Locative/US_011_Methode_Locative.md)

## Dev Agent Record

### Context Reference

- [4-6-rental-yield-calculation.context.xml](4-6-rental-yield-calculation.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.6
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~2-3 hours (calculation logic + UI display + tests)
