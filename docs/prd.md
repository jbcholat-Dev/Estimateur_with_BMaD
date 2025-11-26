# PRD – Estimateur Immobilier Automatisé v1.0

> **Document Type**: Product Requirements Document (PRD)  
> **Project**: Estimateur-Immo  
> **Version**: 1.0 (BMAD Migration)  
> **Status**: 🟢 Active - 80% Complete  
> **Owner**: Jean-Baptiste CHOLAT  
> **Created**: 2025-11-20  
> **Last Updated**: 2025-11-26  
> **Method**: BMad Method (Greenfield)

---

## 1. Executive Summary

### 1.1 Mission Statement

> 🎯 **Réduire le temps de production des estimations immobilières de 50%** en automatisant la collecte, l'analyse et le calcul de 4 méthodes d'estimation complémentaires, tout en préservant l'expertise métier pour la validation finale.

### 1.2 Problem Statement

Les agents immobiliers du Chablais/Léman passent actuellement **4 à 6 heures par dossier** d'estimation, avec un processus manuel incluant :
- Recherche DVF et extraction de données
- Analyse comparative multi-sources
- Calculs multiples pour chaque méthode
- Recherche d'annonces concurrentes
- Validation visuelle fastidieuse (pas de Street View intégré)
- Absence d'outillage unifié pour exploiter DVF+ et scanner le web

### 1.3 Proposed Solution

Application Streamlit unifiée avec **5 onglets dédiés** (4 méthodes d'estimation + synthèse) automatisant la collecte, le calcul et la visualisation des données immobilières.

### 1.4 Current Status

> ⚠️ **Note**: Statut révisé après code review du 2025-11-26

| Metric | Status |
|--------|--------|
| Overall Progress | ████░░░░░░ **40%** |
| EPIC 1 (DVF+) | 🟡 Avancé - Tests à compléter |
| EPIC 2 (Perplexity) | 🟠 Partiel - Non fonctionnel |
| EPIC 3 (Additionnelle) | 🚧 To-do |
| EPIC 4 (Locative) | 🚧 To-do |
| EPIC 5 (Synthèse) | 🚧 To-do |
| Tests | ⚠️ À valider (certains tests cassés) |
| Database | ✅ 56,216+ DVF+ mutations |

**Corrections effectuées (2025-11-26):**
- ✅ Ajout dépendance `pyproj` manquante
- ✅ Correction bug `st.histogram()` → `plotly histogram`
- ✅ Isolation fichiers obsolètes dans `src/_obsolete/`

---

## 2. Personas & Users

### 2.1 Primary Persona: Agent Immobilier Chablais

| Attribute | Description |
|-----------|-------------|
| **Nom** | Marie, Agent Immobilier |
| **Contexte** | Travaille dans la zone Chablais/Annemasse (74), marché hétérogène avec volume limité |
| **Objectifs** | Produire des estimations fiables rapidement, justifier le prix auprès des vendeurs |
| **Pain Points** | 4-6h par estimation, processus répétitif, validation visuelle manuelle |
| **Compétences Tech** | Utilisatrice Notion, confortable avec interfaces web simples |
| **Success Metric** | Temps estimation < 2.5h, 3-4 méthodes utilisées systématiquement |

### 2.2 Secondary Users

| User Type | Usage |
|-----------|-------|
| **Directeur d'agence** | Supervision qualité, métriques globales |
| **Notaire** | Consultation rapports pour transactions |

---

## 3. Business Objectives & Success Criteria

### 3.1 Business Objectives

| Objective | Target | Current |
|-----------|--------|---------|
| **Gain de temps** | Réduction 50% (4-6h → 2-3h) | En validation |
| **Standardisation** | Processus unifié 4 méthodes | 2/4 implémentées |
| **Qualité** | Validation visuelle facilitée (carte + Street View) | ✅ Active |
| **Traçabilité** | Pondération documentée et ajustable | 🚧 EPIC 5 |

### 3.2 Key Performance Indicators (KPIs)

| KPI | Target | Measurement |
|-----|--------|-------------|
| Taux d'adoption | 80% estimations via outil | Après 2 mois usage |
| Temps moyen estimation | 2.5h (vs 5h avant) | Timer applicatif |
| Méthodes utilisées/estimation | 3-4 (vs 2 avant) | Analytics |
| Satisfaction utilisateur | 8/10 | Feedback agents |
| Taux visualisation Street View | > 70% | Event tracking |
| Performance calculs | < 3s par onglet | Monitoring |

---

## 4. Functional Requirements

### 4.1 Architecture: 5 Onglets

```
📦 60 Story Points Total
├── Phase 1 (34 pts) ✅ COMPLETE
│   ├── EPIC 1: Comparables Vendues (DVF+) - 21 pts ✅
│   └── EPIC 2: Comparables en Vente (Perplexity) - 13 pts ✅
│
└── Phase 2 (26 pts) 🚧 REMAINING
    ├── EPIC 3: Méthode Additionnelle (Maisons) - 8 pts
    ├── EPIC 4: Méthode Locative (Appartements) - 5 pts
    └── EPIC 5: Synthèse et Pondération - 13 pts
```

### 4.2 EPIC 1: Onglet Comparables Vendues (DVF+) 🟡

**Objectif**: Analyser les transactions passées similaires au bien estimé

**Statut**: 🟡 **AVANCÉ** - Code présent, tests à valider

| User Story | Description | Status |
|------------|-------------|--------|
| US1 | Formulaire de saisie du bien à estimer | ✅ |
| US2 | Calcul similarité et affichage top 30 comparables DVF+ | ✅ |
| US3 | Carte interactive avec marqueurs colorés selon similarité | ✅ |
| US4 | Street View au clic sur marqueur | ✅ |
| US5 | Filtres manuels (rayon, années, similarité) | ✅ |
| US6 | Sélection checkbox et calcul métriques | ✅ |
| US7 | Colonne prix ajusté pouvoir d'achat | ✅ |

**Features Implemented**:
- Calcul automatique score similarité (top 30 comparables)
- Filtrage manuel (sliders : rayon km, années, % similarité min)
- Sélection checkbox (5-7 biens retenus)
- Métriques : médiane, prix/m², boxplot
- Carte interactive Folium avec marqueurs colorés
- Street View intégré
- Export PDF (ReportLab)

### 4.3 EPIC 2: Onglet Comparables en Vente (Perplexity) 🟠

**Objectif**: Analyser les annonces actuelles du marché

**Statut**: 🟠 **PARTIEL** - Code présent mais non testé en conditions réelles

| User Story | Description | Status |
|------------|-------------|--------|
| US8 | Intégration API Perplexity scan annonces web | ✅ |
| US9 | Carte, filtres et sélection onglet comparables en vente | ✅ |

**Features Implemented**:
- Scan web via API Perplexity (SeLoger, LeBonCoin, etc.)
- Pydantic V2 models avec validators
- Async API calls avec httpx
- Retry exponential backoff
- Geocoding enrichment via Google Maps
- 3 tabs UI: Tableau, Carte Folium, Statistiques

### 4.4 EPIC 3: Onglet Méthode Additionnelle (Maisons) 🚧

**Objectif**: Calculer valeur terrain + coût construction + ajustements

**Statut**: 🚧 **TO-DO** - 8 Story Points

| User Story | Description | Status |
|------------|-------------|--------|
| US10 | Méthode additionnelle avec recherche Perplexity prix zone | 🚧 |

**Données d'entrée**:
- Surface terrain (m²)
- Surface habitable (m²)
- Coefficient vétusté (%)
- Coefficient environnement (%)

**Automatisation Perplexity**:
- Recherche prix/m² terrain dans la zone
- Recherche coût construction neuf dans la zone

**Formule**:
```javascript
Valeur brute = (Terrain × Prix/m² terrain) + (Surface × Coût construction/m²)
Valeur ajustée = Valeur brute × (1 + Coef environnement) × (1 - Coef vétusté)
```

### 4.5 EPIC 4: Onglet Méthode Locative (Appartements) 🚧

**Objectif**: Calculer valeur basée sur rendement locatif

**Statut**: 🚧 **TO-DO** - 5 Story Points

| User Story | Description | Status |
|------------|-------------|--------|
| US11 | Méthode locative avec recherche Perplexity taux rendement | 🚧 |

**Formule**:
```javascript
Loyer annuel = Loyer mensuel × 12
Valeur bien = Loyer annuel / Taux rendement
```

### 4.6 EPIC 5: Onglet Synthèse et Pondération 🚧

**Objectif**: Agréger les 4 méthodes avec pondération ajustable

**Statut**: 🚧 **TO-DO** - 13 Story Points

| User Story | Description | Status |
|------------|-------------|--------|
| US12 | Pondération ajustable avec contrainte 100% | 🚧 |
| US13 | Graphique comparatif horizontal vendus vs en vente | 🚧 |

**Logique conditionnelle**:

| Type Bien | Comparative | Concurrentielle | Additionnelle | Locative |
|-----------|-------------|-----------------|---------------|----------|
| Maisons | 50% | 30% | 20% | ❌ |
| Appartements | 50% | 30% | ❌ | 20% |

---

## 5. Moteur de Similarité (Algorithme Core)

### 5.1 Score de Similarité (Pondération 100%)

**Critères obligatoires (55%)**:

| Critère | Poids | Règle |
|---------|-------|-------|
| Type de bien | 15% | Identique=100%, Différent=0% |
| Surface habitable | 15% | `100 - min(100, |Δsurface|/surface_cible × 100)` |
| Localisation | 15% | Même commune=100%, 5km=70%, 10km=40%, >10km=0% |
| Période construction | 10% | Même=100%, Adjacente=60%, Autre=30% |

**Critères détaillés (30%)**:

| Critère | Poids | Règle |
|---------|-------|-------|
| Nombre de pièces | 10% | Identique=100%, ±1=70%, ±2=40% |
| DPE | 10% | Identique=100%, ±1 lettre=70%, ±2=40% |
| Surface terrain | 10% | Maisons uniquement, formule surface |

**Critère temporel (15%)**:

| Ancienneté | Score |
|------------|-------|
| < 1 an | 100% |
| 1-2 ans | 95% |
| 2-3 ans | 90% |
| 3-5 ans | 80% |
| > 5 ans | 60% |

### 5.2 Ajustement Pouvoir d'Achat

```javascript
Prix ajusté = Prix origine × (Taux emprunt transaction / Taux emprunt actuel)
```

**Exemple**: Bien vendu 500k€ à taux 1.2%, taux actuel 4%  
→ Prix ajusté = 500k × (1.2/4) = **150k€** (pouvoir d'achat équivalent)

---

## 6. Non-Functional Requirements (NFRs)

### 6.1 Performance

| Requirement | Target | Current |
|-------------|--------|---------|
| Temps calcul par onglet | < 3 secondes | ✅ ~2-5s |
| Temps réponse API Perplexity | < 5 secondes | ✅ ~2-5s |
| Geocoding latency | < 1 seconde | ✅ ~0.5s (cached) |
| Streamlit render | < 1 seconde | ✅ (session cached) |

### 6.2 Scalability

| Requirement | Target | Current |
|-------------|--------|---------|
| Concurrent users | 10+ | Testé jusqu'à 5 |
| Database records | 100K+ | ✅ 56,216 indexed |
| Map markers | 100+ sans lag | 🟡 Optimisation planifiée |

### 6.3 Security

| Requirement | Implementation | Status |
|-------------|----------------|--------|
| API Keys protection | `.env.local` (gitignored) | ✅ |
| Input validation | Pydantic V2 validators | ✅ |
| SQL injection prevention | SQLAlchemy ORM parameterized | ✅ |
| Config validation | `Config.validate()` on startup | ✅ |

### 6.4 Reliability

| Requirement | Target |
|-------------|--------|
| Uptime | 99% (hors maintenance) |
| Error recovery | Retry exponential backoff |
| Data backup | Supabase automated |

### 6.5 Maintainability

| Requirement | Implementation | Status |
|-------------|----------------|--------|
| Code style | PEP 8 compliant | ✅ |
| Type hints | Mandatory on all functions | ✅ |
| Docstrings | Google style (3+ lines) | ✅ |
| Test coverage | >80% critical paths | ✅ |

---

## 7. Technical Stack

### 7.1 Core Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Streamlit (Python 3.10+) |
| **Backend** | Python 3.10+ |
| **Database** | Supabase PostgreSQL + PostGIS |
| **Hosting** | Streamlit Cloud / Vercel |

### 7.2 External APIs

| API | Usage | Budget |
|-----|-------|--------|
| Google Maps | Geocoding, Street View | 200€/mois max |
| Perplexity API | Scan web, recherches prix | À définir |
| Banque de France | Taux emprunt historique | Gratuit |
| API Adresse Etalab | Géocodage backup | Gratuit |

### 7.3 Libraries

| Category | Libraries |
|----------|-----------|
| Data | pandas, geopandas, numpy |
| Visualization | folium, streamlit-folium, plotly |
| Database | psycopg2, sqlalchemy, geoalchemy2 |
| Async | httpx >= 0.24.0 |
| Validation | pydantic >= 2.0.0 |
| Export | reportlab >= 4.0.0 |

### 7.4 Data Architecture

**Schema**: `dvf_plus_2025_2`

| Table | Description | Records |
|-------|-------------|---------|
| `dvf_plus_mutation` | Transactions DVF+ | 56,216+ |
| `dvf_plus_adresse` | Adresses | - |
| `dvf_plus_adresse_local` | Détails locaux | - |

**Spatial Indexing**: PostGIS GIST indexes on `geomlocmut`  
**Coordinate System**: Lambert 93 (EPSG:2154) → WGS84 (EPSG:4326)

---

## 8. Scope & Constraints

### 8.1 In Scope v1.0

✅ 5 onglets fonctionnels (4 méthodes + synthèse)  
✅ Calcul automatique similarité + sélection manuelle  
✅ Carte interactive + Street View au clic  
✅ Intégration API Perplexity (3 usages)  
✅ Ajustement pouvoir d'achat (taux emprunt)  
✅ Pondération ajustable avec contrainte 100%  
✅ Graphique comparatif synthèse  
✅ Export résultats PDF

### 8.2 Out of Scope v1.0

❌ Score de fiabilité automatique  
❌ Import automatique depuis Notion CRM  
❌ Génération rapport client complet stylisé  
❌ Historique comparatif estimations multiples  
❌ Application mobile  
❌ Migration Next.js (planifiée v2.0+)

### 8.3 Constraints

| Type | Constraint |
|------|------------|
| Budget API Google Maps | 200€/mois max |
| Budget API Perplexity | À définir selon volumétrie |
| Données DVF+ | Mise à jour semestrielle (Cerema) |
| Couverture Street View | Partielle en zone rurale |
| Outil d'assistance | Validation humaine obligatoire |
| Spécificités Chablais | Expertise agent requise |

---

## 9. Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Couverture Street View limitée zone rurale | Moyenne | Moyen | Fallback vers satellite view, indication "non disponible" |
| Coûts API Perplexity élevés | Moyenne | Élevé | Caching agressif, quotas utilisateur, monitoring |
| Qualité données DVF+ (erreurs) | Faible | Moyen | Algorithme robuste, validation outliers automatique |
| Performance map 100+ markers | Moyenne | Moyen | Clustering markers, lazy loading |
| Adoption utilisateurs | Faible | Élevé | UX intuitive, formation, feedback loop |
| Dépendance API externes (downtime) | Faible | Élevé | Retry logic, graceful degradation, cache |

---

## 10. Roadmap & Milestones

### 10.1 Completed Phases

| Phase | Duration | Status |
|-------|----------|--------|
| Phase 0: Setup & Data | 1 semaine | ✅ Complete |
| Phase 1-2: Infrastructure & Backend | 2 semaines | ✅ Complete |
| Phase 3: Estimation Algorithm | 1 semaine | ✅ Complete |
| Phase 4: Streamlit MVP (EPIC 1) | 2 semaines | ✅ Complete |
| Phase 5: EPIC 2 Perplexity | 1 semaine | ✅ Complete |

### 10.2 Remaining Phases

| Phase | Content | Estimated Duration |
|-------|---------|-------------------|
| Phase 6 | EPIC 3: Méthode Additionnelle | 1 semaine |
| Phase 7 | EPIC 4: Méthode Locative | 0.5 semaine |
| Phase 8 | EPIC 5: Synthèse & Pondération | 1 semaine |
| Phase 9 | Polish & Production | 0.5 semaine |

**Remaining Effort**: ~3 semaines  
**Total Project Duration**: ~11 semaines (8 complete + 3 remaining)

---

## 11. User Stories Summary

### 11.1 Complete (Phase 1)

| ID | Story | Epic | SP | Status |
|----|-------|------|-----|--------|
| US1 | Formulaire de saisie du bien à estimer | EPIC 1 | 3 | ✅ |
| US2 | Calcul similarité et affichage top 30 comparables DVF+ | EPIC 1 | 5 | ✅ |
| US3 | Carte interactive avec marqueurs colorés selon similarité | EPIC 1 | 3 | ✅ |
| US4 | Street View au clic sur marqueur | EPIC 1 | 2 | ✅ |
| US5 | Filtres manuels (rayon, années, similarité) | EPIC 1 | 3 | ✅ |
| US6 | Sélection checkbox et calcul métriques | EPIC 1 | 3 | ✅ |
| US7 | Colonne prix ajusté pouvoir d'achat | EPIC 1 | 2 | ✅ |
| US8 | Intégration API Perplexity scan annonces web | EPIC 2 | 8 | ✅ |
| US9 | Carte, filtres et sélection onglet comparables en vente | EPIC 2 | 5 | ✅ |

### 11.2 Remaining (Phase 2)

| ID | Story | Epic | SP | Status |
|----|-------|------|-----|--------|
| US10 | Méthode additionnelle avec recherche Perplexity prix zone | EPIC 3 | 8 | 🚧 |
| US11 | Méthode locative avec recherche Perplexity taux rendement | EPIC 4 | 5 | 🚧 |
| US12 | Pondération ajustable avec contrainte 100% | EPIC 5 | 8 | 🚧 |
| US13 | Graphique comparatif horizontal vendus vs en vente | EPIC 5 | 5 | 🚧 |

---

## 12. Formulaire de Saisie Initial

### 12.1 Champs Obligatoires

| Champ | Type | Validation |
|-------|------|------------|
| Adresse | Text + Geocoding | Google Maps API |
| Type de bien | Select | Maison / Appartement |
| Surface habitable | Number (m²) | > 0 |
| Nombre de pièces | Number | 1-20 |
| DPE | Select | A-G |

### 12.2 Champs Conditionnels

| Condition | Champ | Type |
|-----------|-------|------|
| Si Maison | Taille terrain (m²) | Number |

### 12.3 Champs Ajustements

| Champ | Type | Usage |
|-------|------|-------|
| Coefficient vétusté (%) | Slider 0-50% | État général du bien |
| Coefficient environnement (%) | Slider -20% à +20% | Nuisances, vue, etc. |
| Valeur locative mensuelle (€) | Number | Méthode locative |

---

## 13. Appendices

### A. Legacy Documentation Reference

| Document | Location |
|----------|----------|
| Original Notion PRD | `docs/docs_legacy/01_Specification/NOTION_PRD_RAW.md` |
| Project Status | `docs/docs_legacy/PROJECT_STATUS.md` |
| Architecture | `docs/docs_legacy/architecture.md` |
| Data Models | `docs/docs_legacy/data-models.md` |
| EPIC Specs | `docs/docs_legacy/Specs/` |

### B. API Documentation

- **Perplexity API**: Scan annonces, prix zones, taux rendement
- **Google Maps API**: Geocoding, Street View
- **Supabase**: PostgreSQL + PostGIS REST API

### C. Testing Strategy

| Level | Framework | Coverage |
|-------|-----------|----------|
| Unit | pytest | 61/61 tests (100%) |
| Integration | pytest + mocks | All external calls |
| E2E | Manual (Streamlit UI) | Critical paths |

---

> ✅ **PRD Status**: Migrated to BMAD format  
> **Owner**: Jean-Baptiste CHOLAT  
> **Migration Date**: 2025-11-26  
> **Source**: Notion PRD + Legacy Docs  
> **Next Action**: Complete remaining EPICs (3, 4, 5)

