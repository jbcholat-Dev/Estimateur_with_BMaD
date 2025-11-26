# Project Overview

## Executive Summary

**Estimation-immo-1** is a real estate estimation application for the Haute-Savoie region (74), specifically the Chablais/Annemasse area. Built as a Streamlit MVP, it aims to reduce estimation time by 50% (from 4-6h to 2-3h) by automating the search for comparable properties and providing data-driven valuations.

The application leverages **DVF+ data** (French government real estate transaction data) and uses a multi-criteria scoring algorithm to identify and rank comparable properties. It features interactive maps, detailed analytics, and PDF report generation.

## Technology Stack

| Category | Technology | Description |
|----------|------------|-------------|
| **Language** | Python 3.10+ | Core programming language |
| **Frontend** | Streamlit | Interactive web application framework |
| **Database** | Supabase | PostgreSQL with PostGIS for geospatial data |
| **Data Processing** | Pandas, NumPy | Data manipulation and analysis |
| **Geospatial** | Folium, Geopy | Map visualization and geocoding |
| **Visualization** | Plotly | Interactive charts and graphs |
| **External APIs** | Google Maps, Perplexity | Geocoding and market data enrichment |
| **Testing** | Pytest | Unit and integration testing |

## Architecture Classification

- **Type:** Monolith
- **Pattern:** Data-Centric Web Application
- **Structure:** Single repository with modular Python components

## Repository Structure

The project follows a modular structure:

- **`main.py`**: Application entry point and navigation controller.
- **`src/`**: Core source code.
  - **`ui/`**: User interface modules (EPICs).
  - **`streamlit_components/`**: Reusable UI widgets.
  - **`supabase_data_retriever.py`**: Data access layer.
  - **`estimation_algorithm.py`**: Business logic.
- **`docs/`**: Project documentation and specifications.
- **`tests/`**: Test suite.

## Documentation Links

- [Source Tree Analysis](./source-tree-analysis.md)
- [Architecture](./architecture.md)
- [Data Models](./data-models.md)
- [Component Inventory](./component-inventory.md)
- [Development Guide](./development-guide.md)
- [API Contracts](./api-contracts.md)
