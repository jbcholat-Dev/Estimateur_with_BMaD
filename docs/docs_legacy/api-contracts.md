# API Contracts

## Overview
This application is a **consumer** of external APIs and does not expose its own REST/GraphQL API. It interacts with the following services:

## External Services

### 1. Supabase (Database)
- **Protocol**: PostgreSQL Wire Protocol (via `sqlalchemy`/`psycopg2`)
- **Usage**:
    - Fetching DVF+ mutation data
    - Executing PostGIS spatial queries (`ST_DWithin`)
    - Retrieving market statistics

### 2. Google Maps Platform
- **Service**: Geocoding API
- **Usage**: Converting user-entered addresses into Latitude/Longitude coordinates.
- **Client**: `googlemaps` Python client.

### 3. Perplexity AI (Planned)
- **Service**: LLM Search API
- **Usage**: Retrieving real-time market data and active listings (EPIC 2).
- **Authentication**: Bearer Token via `PERPLEXITY_API_KEY`.

## Internal Data Interfaces
While not a public API, the application uses structured data objects for internal communication:

### `ComparableProperty`
Data structure representing a sold property found in DVF+.
- `id`: Unique mutation ID
- `date`: Sale date
- `price`: Sale price
- `surface`: Built surface (m²)
- `location`: (Lat, Lon) tuple
- `distance`: Distance from target property (km)
