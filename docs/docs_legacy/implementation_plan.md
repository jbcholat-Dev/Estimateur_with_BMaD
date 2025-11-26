# Implementation Plan - Address Retrieval Refactor

## Goal Description
Switch the address retrieval mechanism for comparable properties from an external reverse geocoding service (or geometric calculation) to a direct database join. This ensures 100% accuracy by using the official address data linked to the transaction in the DVF+ database.

## User Review Required
> [!IMPORTANT]
> This change modifies the core SQL query in `SupabaseDataRetriever`. It assumes that `dvf_plus_adresse_local` and `dvf_plus_adresse` are correctly populated and linked for all mutations. If data is missing in these tables, some addresses might be null.

## Proposed Changes

### Data Retrieval Layer

#### [MODIFY] [supabase_data_retriever.py](file:///c:/Users/jbcho/Estimation-immo-1/src/supabase_data_retriever.py)
- **Update SQL Query**:
    - Add `LEFT JOIN dvf_plus_2025_2.dvf_plus_adresse_local dal ON m.idmutation = dal.idmutation`
    - Add `LEFT JOIN dvf_plus_2025_2.dvf_plus_adresse da ON dal.idadresse = da.idadresse`
    - Select address fields: `da.novoie`, `da.btq`, `da.typvoie`, `da.voie`, `da.codepostal`, `da.commune`.
- **Remove Reverse Geocoding**:
    - Delete the import `from src.utils.geocoding import reverse_geocode`.
    - Remove the loop that calls `reverse_geocode`.
- **Address Formatting**:
    - Construct the `adresse` string directly from the SQL result columns (e.g., `f"{novoie} {typvoie} {voie}, {codepostal} {commune}"`).

## Verification Plan

### Automated Tests
- Run `pytest tests/integration/test_supabase_data_retriever.py` (if it exists) to verify data fetching.
- Since we don't have specific tests for this, we will rely on manual verification via the `main` block in `supabase_data_retriever.py`.

### Manual Verification
- Run `python src/supabase_data_retriever.py`.
- Check the output to ensure addresses are printed correctly and look like real addresses (not coordinates).
