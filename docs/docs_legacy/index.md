# Estimation-immo-1 Documentation

## Project Overview

- **Type:** Monolith (Data-Centric Web App)
- **Primary Language:** Python 3.10+
- **Architecture:** Layered Monolith (Streamlit + Supabase)

**Estimation-immo-1** is a real estate estimation tool for the Haute-Savoie region, leveraging DVF+ data and AI to provide accurate property valuations.

## Quick Reference

- **Tech Stack:** Streamlit, Python, Supabase (PostGIS), Pandas, Folium
- **Entry Point:** `main.py`
- **Key Data Source:** DVF+ (Demande de Valeurs Foncières)

## Generated Documentation

- [Project Overview](./project-overview.md)
- [Architecture](./architecture.md)
- [Source Tree Analysis](./source-tree-analysis.md)
- [Component Inventory](./component-inventory.md)
- [Data Models](./data-models.md)
- [API Contracts](./api-contracts.md)
- [Development Guide](./development-guide.md)

## Existing Documentation

- [Project Status](../PROJECT_STATUS.md) - Current development status and roadmap
- [Detailed Specifications](./Specs/INDEX.md) - EPICs and User Stories
- [Claude Instructions](../CLAUDE.md) - Guidelines for AI assistants
- [Readme](../README.md) - General project introduction

## Getting Started

1.  **Install**: `pip install -r requirements.txt`
2.  **Configure**: Set up `.env` with Supabase/Google keys.
3.  **Run**: `streamlit run main.py`

For detailed instructions, see the [Development Guide](./development-guide.md).
