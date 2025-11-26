# Data Models

## Database Schema

The application uses **Supabase (PostgreSQL)** with the **PostGIS** extension for geospatial data.
The primary schema is `dvf_plus_2025_2`.

## Tables

### `dvf_plus_mutation`
Stores real estate transaction details (mutations).

| Column | Type | Description |
|--------|------|-------------|
| `idmutation` | BigInt | Primary Key |
| `idmutinvar` | Varchar | Invariant Mutation ID |
| `idopendata` | Text | OpenData ID |
| `idnatmut` | Integer | Nature of mutation code |
| `codservch` | Text | Service code |
| `refdoc` | Text | Document reference |
| `datemut` | Date | Date of transaction |
| `anneemut` | Integer | Year of transaction |
| `moismut` | Integer | Month of transaction |
| `coddep` | Text | Department code (e.g., '74') |
| `libnatmut` | Text | Nature of mutation label (e.g., 'Vente') |
| `nbartcgi` | BigInt | Number of CGI articles |
| `l_artcgi` | Array | List of CGI articles |
| `vefa` | Boolean | Sale in Future State of Completion |
| `valeurfonc` | Numeric | Transaction value (Price in Euros) |
| `nbdispo` | BigInt | Number of dispositions |
| `nblot` | Numeric | Number of lots |
| `nbcomm` | BigInt | Number of communes |
| `l_codinsee` | Array | List of INSEE codes |
| `nbsection` | BigInt | Number of sections |
| `l_section` | Array | List of sections |
| `nbpar` | BigInt | Number of parcels |
| `l_idpar` | Array | List of parcel IDs |
| `nbparmut` | BigInt | Number of mutated parcels |
| `l_idparmut` | Array | List of mutated parcel IDs |
| `nbsuf` | BigInt | Number of SUF |
| `sterr` | Numeric | Land surface area |
| `l_dcnt` | Array | List of DCNT |
| `nbvolmut` | BigInt | Number of mutated volumes |
| `nblocmut` | BigInt | Number of premises in mutation |
| `l_idlocmut` | Array | List of premises IDs |
| `nblocmai` | BigInt | Number of houses |
| `nblocapt` | BigInt | Number of apartments |
| `nblocdep` | BigInt | Number of dependencies |
| `nblocact` | BigInt | Number of business premises |
| `nbapt1pp` | BigInt | Count of 1-room apartments |
| `nbapt2pp` | BigInt | Count of 2-room apartments |
| `nbapt3pp` | BigInt | Count of 3-room apartments |
| `nbapt4pp` | BigInt | Count of 4-room apartments |
| `nbapt5pp` | BigInt | Count of 5+ room apartments |
| `nbmai1pp` | BigInt | Count of 1-room houses |
| `nbmai2pp` | BigInt | Count of 2-room houses |
| `nbmai3pp` | BigInt | Count of 3-room houses |
| `nbmai4pp` | BigInt | Count of 4-room houses |
| `nbmai5pp` | BigInt | Count of 5+ room houses |
| `sbati` | Numeric | Total built surface area (m²) |
| `sbatmai` | Numeric | Built surface area of houses |
| `sbatapt` | Numeric | Built surface area of apartments |
| `sbatact` | Numeric | Built surface area of business premises |
| `sapt1pp` | Numeric | Surface of 1-room apartments |
| `sapt2pp` | Numeric | Surface of 2-room apartments |
| `sapt3pp` | Numeric | Surface of 3-room apartments |
| `sapt4pp` | Numeric | Surface of 4-room apartments |
| `sapt5pp` | Numeric | Surface of 5+ room apartments |
| `smai1pp` | Numeric | Surface of 1-room houses |
| `smai2pp` | Numeric | Surface of 2-room houses |
| `smai3pp` | Numeric | Surface of 3-room houses |
| `smai4pp` | Numeric | Surface of 4-room houses |
| `smai5pp` | Numeric | Surface of 5+ room houses |
| `geomlocmut` | Geometry | Mutation location point (Lambert 93) |
| `geomparmut` | Geometry | Mutated parcels geometry |
| `geompar` | Geometry | Parcels geometry |
| `codtypbien` | Text | Property type code |
| `libtypbien` | Text | Property type label (e.g., 'APPARTEMENT') |

### `dvf_plus_adresse`
Stores address information.

| Column | Type | Description |
|--------|------|-------------|
| `idadresse` | BigInt | Primary Key |
| `novoie` | Text | Street number |
| `btq` | Text | Bis/Ter/Quater |
| `codvoie` | Text | Street code |
| `typvoie` | Text | Street type (Rue, Av, etc.) |
| `voie` | Text | Street name |
| `codepostal` | Text | Postal code |
| `commune` | Text | Municipality name |
| `idadrinvar` | Text | Invariant Address ID |
| `coddep` | Text | Department code |

### `dvf_plus_adresse_local`
Link table between addresses and mutations (premises details).

| Column | Type | Description |
|--------|------|-------------|
| `idadresse` | BigInt | Foreign Key to `dvf_plus_adresse` |
| `iddispoloc` | BigInt | Disposition ID |
| `idmutation` | BigInt | Foreign Key to `dvf_plus_mutation` |
| `coddep` | Text | Department code |

## Spatial Indexing
- **`geomlocmut`**: Indexed using GIST for efficient `ST_DWithin` queries (radius search).
- **Coordinate System**: Stored in **Lambert 93 (EPSG:2154)**, transformed to **WGS84 (EPSG:4326)** for display on maps.
