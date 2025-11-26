# Source Tree Analysis

## Directory Structure

```
Estimation-immo-1/
├── main.py                          # [ENTRY POINT] Application entry point (Tabs navigation)
├── app.py                           # [LEGACY] Old entry point (kept for reference)
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (Supabase keys)
├── src/                             # [CORE] Source code
│   ├── ui/                          # Feature modules (EPICs)
│   │   └── epic_1_dvf.py            # EPIC 1: DVF Comparables logic & UI
│   ├── streamlit_components/        # Reusable UI components
│   │   ├── form_input.py            # Sidebar input form
│   │   ├── comparables_table.py     # Interactive data table
│   │   ├── map_viewer.py            # Map visualization logic
│   │   ├── pdf_report.py            # PDF generation
│   │   └── dashboard.py             # Analytics dashboard
│   ├── supabase_data_retriever.py   # [DATA] Database access layer (PostGIS)
│   ├── estimation_algorithm.py      # [LOGIC] Scoring and estimation engine
│   ├── comparable_finder.py         # [LOGIC] Search logic for comparables
│   ├── geocoding.py                 # [UTILS] Geocoding service wrapper
│   └── utils/                       # Shared utilities
│       └── finance.py               # Financial calculations
├── docs/                            # Documentation
│   ├── Specs/                       # Detailed specifications
│   ├── project-overview.md          # Project summary
│   └── ...
├── tests/                           # Test suite
│   ├── unit/                        # Unit tests
│   └── integration/                 # Integration tests
└── scripts/                         # Utility scripts
    └── data-import/                 # Data pipeline scripts
```

## Critical Directories

### `src/`
The core logic of the application. It is divided into:
- **`ui/`**: Contains the high-level page logic for each "EPIC" (feature set).
- **`streamlit_components/`**: Contains reusable Streamlit widgets to maintain UI consistency.
- **Root `src/` files**: Contain the business logic (algorithms, data retrieval) separated from the UI.

### `docs/`
Contains all project documentation, including:
- **`Specs/`**: Detailed requirements and user stories for each EPIC.
- **`bmm-workflow-status.yaml`**: BMad Method workflow tracking.

### `tests/`
Contains the `pytest` suite. Tests are critical for ensuring the estimation algorithm's accuracy.

## Entry Points

- **`main.py`**: The primary entry point for running the application (`streamlit run main.py`).
- **`app.py`**: Legacy entry point, currently unused but available for reference.

## Key Files

- **`src/estimation_algorithm.py`**: The heart of the application, containing the logic to score and rank comparable properties.
- **`src/supabase_data_retriever.py`**: Handles all interactions with the Supabase database, including complex PostGIS spatial queries.
- **`src/ui/epic_1_dvf.py`**: The main controller for the "Comparables" feature, orchestrating data fetching, processing, and display.
