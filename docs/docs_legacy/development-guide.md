# Development Guide

## Prerequisites

- **Python**: 3.10 or higher
- **Git**: For version control
- **Supabase Account**: Access to the project database
- **Google Maps API Key**: For geocoding services

## Environment Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/jbcholat/Estimation-immo.git
    cd Estimation-immo
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Linux/Mac
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables:**
    Create a `.env` file in the root directory with the following keys:
    ```ini
    SUPABASE_URL=your_supabase_url
    SUPABASE_DB_PASSWORD=your_db_password
    GOOGLE_MAPS_API_KEY=your_google_maps_key
    PERPLEXITY_API_KEY=your_perplexity_key
    ```

## Running the Application

To start the Streamlit development server:

```bash
streamlit run main.py
```

The application will open in your default browser at `http://localhost:8501`.

## Testing

The project uses `pytest` for testing.

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/unit/test_estimation_algorithm.py
```

## Code Style

- **Formatter**: `black`
- **Linter**: `ruff`

```bash
# Format code
black .

# Check linting
ruff check .
```

## Contribution Workflow

1.  Create a feature branch: `git checkout -b feature/my-feature`
2.  Make changes and commit: `git commit -m "feat: description"`
3.  Push to origin: `git push origin feature/my-feature`
4.  Open a Pull Request.
