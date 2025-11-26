# Component Inventory

## UI Components (`src/streamlit_components/`)

Reusable Streamlit widgets designed to maintain UI consistency across the application.

| Component | File | Description |
|-----------|------|-------------|
| **FormInput** | `form_input.py` | Sidebar form for capturing estimation criteria (Address, Type, Surface, Rooms). |
| **ComparablesTable** | `comparables_table.py` | Interactive table (AgGrid/DataFrame) displaying found comparable properties with sorting and filtering. |
| **MapViewer** | `map_viewer.py` | Folium map wrapper displaying property location and comparables with markers and popups. |
| **PdfReport** | `pdf_report.py` | Utility to generate and download a PDF estimation report. |
| **Dashboard** | `dashboard.py` | Analytics dashboard widgets (charts, metrics) for market trends. |

## Feature Modules (`src/ui/`)

High-level modules corresponding to application "EPICs".

| Module | File | Description |
|--------|------|-------------|
| **Epic 1: DVF Comparables** | `epic_1_dvf.py` | Main controller for the "Comparables" tab. Orchestrates data fetching, map display, and table rendering. |

## Design System
- **Framework**: Streamlit Native Components
- **Styling**: Standard Streamlit theme (light/dark mode compatible)
- **Maps**: OpenStreetMap tiles via Folium
- **Charts**: Plotly Express for interactive visualizations
