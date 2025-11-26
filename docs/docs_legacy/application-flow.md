# Flux de l'Application (Application Flow)

Ce diagramme explique comment les différents fichiers interagissent pour produire une estimation immobilière.

```mermaid
graph TD
    %% --- Styles ---
    classDef entry fill:#f9f,stroke:#333,stroke-width:2px;
    classDef controller fill:#bbf,stroke:#333,stroke-width:2px;
    classDef logic fill:#bfb,stroke:#333,stroke-width:2px;
    classDef data fill:#fbb,stroke:#333,stroke-width:2px;
    classDef ui fill:#ddd,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    classDef external fill:#eee,stroke:#333,stroke-width:1px;

    %% --- Nodes ---
    
    %% Entry Point
    Main[("main.py<br>(Point d'Entrée)")]:::entry
    
    %% Controllers (EPICs)
    Epic1["src/ui/epic_1_dvf.py<br>(Contrôleur EPIC 1)"]:::controller
    
    %% Logic Layer
    Estimator["src/estimation_algorithm.py<br>(Cerveau / Logique)"]:::logic
    
    %% Data Layer
    Retriever["src/supabase_data_retriever.py<br>(Accès Données)"]:::data
    
    %% UI Components
    Form["src/streamlit_components/form_input.py"]:::ui
    Table["src/streamlit_components/comparables_table.py"]:::ui
    Map["src/streamlit_components/map_viewer.py"]:::ui
    PDF["src/streamlit_components/pdf_export.py"]:::ui
    
    %% External
    DB[("Supabase DB<br>(PostgreSQL + PostGIS)")]:::external
    User((Utilisateur)):::external

    %% --- Edges ---

    %% 1. Start
    User -->|"Lance l'app"| Main
    Main -->|"Affiche l'onglet"| Epic1

    %% 2. Input
    Epic1 -->|"Affiche le formulaire"| Form
    Form -->|"Retourne critères<br>(Adresse, Surface, Type)"| Epic1

    %% 3. Data Retrieval
    Epic1 -->|"Demande comparables<br>(Lat, Lon, Rayon)"| Retriever
    Retriever -->|"Requête SQL Spatiale"| DB
    DB -->|"Retourne mutations brutes"| Retriever
    Retriever -->|"Retourne DataFrame<br>(Comparables bruts)"| Epic1

    %% 4. Estimation Logic
    Epic1 -->|"Envoie comparables + Cible"| Estimator
    Estimator -->|"1. Calcule Scores (0-100)<br>2. Estime Prix<br>3. Calcule Fiabilité"| Estimator
    Estimator -->|"Retourne Résultat Complet<br>(Prix, Scores, Confiance)"| Epic1

    %% 5. Display Results
    Epic1 -->|"Affiche Carte"| Map
    Epic1 -->|"Affiche Tableau"| Table
    Epic1 -->|"Génère Rapport"| PDF

    %% Data Flow Details
    Map -.->|"Visualise"| Estimator
    Table -.->|"Affiche détails"| Estimator

```

## Explication des Rôles

### 1. Point d'Entrée (`main.py`)
C'est la porte d'entrée. Il configure la page Streamlit, charge le CSS global et gère la navigation par onglets (Tabs). Il ne contient aucune logique métier, il se contente d'importer et d'afficher le bon "EPIC" (module fonctionnel).

### 2. Contrôleur (`src/ui/epic_1_dvf.py`)
C'est le chef d'orchestre de la fonctionnalité "Comparables".
- Il initialise les services (`Retriever`, `Estimator`).
- Il gère l'état de la session (ce que l'utilisateur a saisi, les résultats actuels).
- Il coordonne le flux : Formulaire -> Récupération Données -> Calcul Estimation -> Affichage Résultats.

### 3. Accès Données (`src/supabase_data_retriever.py`)
C'est le seul fichier qui parle à la base de données.
- Il contient les requêtes SQL complexes (notamment les requêtes géospatiales PostGIS `ST_DWithin`).
- Il transforme les données brutes de la base en objets Python/Pandas utilisables.
- **Nouveauté :** Il récupère maintenant les adresses directement via des jointures SQL.

### 4. Logique Métier (`src/estimation_algorithm.py`)
C'est le "cerveau" mathématique.
- Il ne sait pas ce qu'est une base de données ou une interface web.
- Il prend des données en entrée (le bien cible et une liste de comparables).
- Il applique les règles métier : calcul de score de similarité, pondération, ajustement temporel (inflation), calcul de fiabilité.

### 5. Composants UI (`src/streamlit_components/`)
Ce sont des briques visuelles réutilisables.
- Ils ne font pas de calculs complexes.
- Ils servent juste à afficher joliment les données (une carte, un tableau, un formulaire) ou à générer un fichier (PDF).
