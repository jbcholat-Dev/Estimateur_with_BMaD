# Story 4.4: Rental Yield Valuation Method Form

Status: ready-for-dev

## Story

As Marie (real estate agent),
I want to enter rental income parameters for apartments,
So that I can estimate property valuation via the rental yield method.

## Acceptance Criteria

1. Form renders ONLY if `bien_params.property_type == "Appartement"`
2. Form includes:
   - Monthly Rental Value (€): number input, pre-filled if `bien_params['loyer_mensuel']` available
   - Charges Annual (€): number input, default 0
   - Tax Foncière Annual (€): number input, default 0
   - Other Fees Annual (€): number input, default 0
   - Note text: "Le taux de rendement immobilier sera recherché automatiquement"
   - Button: "Rechercher Taux de Rendement"
3. If `property_type != "Appartement"`: display info message "Méthode locative réservée aux appartements"
4. Form persists across tab switches via `st.session_state`
5. All inputs validate: >= 0 and < 100,000

## Tasks / Subtasks

- [ ] Implement form rendering in `src/ui/epic_4_rental.py` (create render_rental_method() function)
  - [ ] Create conditional rendering: check `property_type == "Appartement"`
  - [ ] Display info message for non-apartments
  - [ ] Create form with number inputs:
    - [ ] Monthly rental (pre-filled or default)
    - [ ] Annual charges (default 0)
    - [ ] Annual tax foncière (default 0)
    - [ ] Other annual fees (default 0)
  - [ ] Validate inputs: all >= 0 and < 100,000
  - [ ] Show error inline if validation fails

- [ ] Implement form layout and styling
  - [ ] Use columns for 2x2 grid layout (matches EPIC 1/2 patterns)
  - [ ] Display note: "Le taux de rendement immobilier sera recherché automatiquement"
  - [ ] Add button: "Rechercher Taux de Rendement"
  - [ ] Use consistent colors/styling from other EPICs

- [ ] Add logging throughout form logic
  - [ ] Log form render: `logger.info(f"[OK] Rental method form rendered for {city}")`
  - [ ] Log property type check: `logger.debug(f"Property type: {property_type}")`
  - [ ] Log input validation: `logger.debug(f"Validated rental inputs: {loyer_mensuel}€/month")`

- [ ] Write unit tests in `tests/unit/test_epic_4_rental_form.py`
  - [ ] Test form renders for Appartement
  - [ ] Test form hidden for Maison
  - [ ] Test monthly rent pre-fill works
  - [ ] Test input validation (positive, < 100k)
  - [ ] Test error display on invalid input

- [ ] Verify form persists via session_state
  - [ ] Confirm no input loss when switching tabs

## Dev Notes

**Architecture Alignment** [Source: docs/architecture.md#Section-6.1]:
- Implements Controller Pattern: part of `src/ui/epic_4_rental.py`
- Conditional rendering: check `bien_params['property_type']` from session state
- Form layout follows EPIC 1/2 patterns (sidebar or main area)

**Components to Use**:
- Reuse session_state pattern from EPIC 2
- Follow form layout from `src/streamlit_components/form_input.py`
- Use Streamlit `st.number_input()`, `st.write()`, `st.button()`, `st.columns()`

**Error Handling**:
- If `bien_params` is None: display info message and return
- If validation fails: show inline error message

**Testing Strategy** [Source: docs/architecture.md#Section-14]:
- Unit: Conditional rendering, input validation
- Manual E2E: Form persists across tab switches
- Coverage target: 85%

### Project Structure Notes

- File: `src/ui/epic_4_rental.py` (created in Story 4.1)
- New test file: `tests/unit/test_epic_4_rental_form.py`
- No conflicts; aligns with EPIC 1/2 patterns

### References

- [Architecture: Controller Pattern](docs/architecture.md#Section-6.1)
- [Architecture: Session State Structure](docs/architecture.md#Section-8.3)
- [EPIC 4 Tech Spec: Story 4.4](docs/sprint-artifacts/tech-spec-epic-4.md#Story-44)
- [epics.md: Story 4.4 Details](docs/epics.md#Story-44)
- [Legacy Reference: US-11 Form](docs/docs_legacy/Specs/EPIC_004_Methode_Locative/US_011_Methode_Locative.md)

## Dev Agent Record

### Context Reference

- [4-4-rental-yield-valuation-method-form.context.xml](4-4-rental-yield-valuation-method-form.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.4
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~2-3 hours (form UI + tests)
