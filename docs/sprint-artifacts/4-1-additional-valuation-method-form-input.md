# Story 4.1: Additional Valuation Method Form Input

Status: ready-for-dev

## Story

As a developer implementing EPIC 4,
I want to create a form for collecting terrain size and displaying adjustment coefficients,
So that users can input parameters for the additional valuation method (houses only).

## Acceptance Criteria

1. Form renders ONLY if `bien_params.property_type == "Maison"`
2. Form includes:
   - Terrain Size (m²): number input, pre-filled from `bien_params['terrain_size']` if available
   - Note text: "Les prix au m² et coûts de construction seront recherchés automatiquement via Perplexity"
   - Vetuste Coefficient: read-only display of `bien_params['vetuste_coef']` (%)
   - Environnement Coefficient: read-only display of `bien_params['environnement_coef']` (%)
   - Button: "Rechercher Prix Terrain & Coûts Construction"
3. If `property_type != "Maison"`: display info message "Méthode additionnelle réservée aux maisons"
4. Form persists across tab switches via `st.session_state`
5. Terrain size input validates: > 0 and < 100,000 m²

## Tasks / Subtasks

- [ ] Create controller file `src/ui/epic_4_rental.py` following Controller Pattern (Architecture section 6.1)
  - [ ] Import required modules (streamlit, logging, typing)
  - [ ] Define `render()` function as entry point
  - [ ] Implement conditional rendering for property_type check

- [ ] Implement form rendering for Maison properties
  - [ ] Create sidebar form with Streamlit components (`st.number_input`, `st.write`, `st.button`)
  - [ ] Pre-fill terrain_size from `bien_params['terrain_size']` if present
  - [ ] Display read-only coefficients using `st.metric()` or `st.write()`
  - [ ] Validate input: terrain_size must be positive and < 100,000

- [ ] Implement conditional rendering for non-Maison properties
  - [ ] Display `st.info()` message: "Méthode additionnelle réservée aux maisons"
  - [ ] Return early from function

- [ ] Add logging throughout form logic
  - [ ] Log when form renders: `logger.info(f"[OK] Additional method form rendered for {city}")`
  - [ ] Log property type checks: `logger.debug(f"Property type: {property_type}")`

- [ ] Write unit tests in `tests/unit/test_epic_4_form.py`
  - [ ] Test form renders for Maison
  - [ ] Test form hidden for Appartement
  - [ ] Test terrain_size pre-fill works
  - [ ] Test input validation

- [ ] Verify form persists via session_state
  - [ ] Confirm no input loss when switching tabs

## Dev Notes

**Architecture Alignment** [Source: docs/architecture.md#Section 6.1]:
- Implements Controller Pattern: `render()` function called from `main.py` tab registration
- Follows Service Pattern for `bien_params` retrieval from `st.session_state`
- Session state structure defined: `bien_params['property_type']`, `bien_params['terrain_size']`, `bien_params['vetuste_coef']`, `bien_params['environnement_coef']`

**Components to Use**:
- Reuse `st.session_state.get('bien_params')` pattern from EPIC 2 controllers
- Follow form layout patterns from `src/streamlit_components/form_input.py`
- Use same styling/colors as EPIC 1 & 2

**Error Handling**:
- If `bien_params` is None: display info message and return (same as EPIC 2)
- If terrain_size invalid: show validation error inline

**Testing Strategy** [Source: docs/architecture.md#Section 14.2]:
- Unit: Form conditional rendering, input validation
- Manual E2E: Form persists across tab switches
- Coverage target: 85%

### Project Structure Notes

- New file: `src/ui/epic_4_rental.py` (follows naming convention: `epic_X_name.py`)
- New test file: `tests/unit/test_epic_4_form.py`
- No conflicts with existing structure; aligns with EPIC 1/2 patterns

### References

- [Architecture: Controller Pattern](docs/architecture.md#Section-6.1)
- [Architecture: Session State Structure](docs/architecture.md#Section-8.3)
- [EPIC 4 Tech Spec: Story 4.1](docs/sprint-artifacts/tech-spec-epic-4.md#Story-41)
- [epics.md: Story 4.1 Details](docs/epics.md#Story-41)
- [Legacy Reference: US-10 from old EPIC 3](docs/docs_legacy/Specs/EPIC_003_Methode_Additionnelle/US_010_Methode_Additionnelle.md)

## Dev Agent Record

### Context Reference

- [4-1-additional-valuation-method-form-input.context.xml](4-1-additional-valuation-method-form-input.context.xml)

### Agent Model Used

Claude 3.5 Sonnet (via BMAD SM Agent)

### Debug Log References

### Completion Notes List

### File List

---

**Story ID**: 4.1
**Status**: drafted
**Date Created**: 2025-11-28
**Sprint**: EPIC 4
**Effort**: ~2-3 hours (form UI + tests)
