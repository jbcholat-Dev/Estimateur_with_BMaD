#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Component: EPIC 2 - Comparables en Vente (API Perplexity)
US-8 / US-9: Recherche biens en vente + visualisation interactive
Phase 5 - Streamlit MVP
"""

import streamlit as st
import pandas as pd
import logging
import asyncio
import folium
from streamlit_folium import st_folium
from datetime import datetime
from io import StringIO
from typing import Optional, Dict, List

from src.perplexity_retriever import get_perplexity_retriever
from src.utils.geocoding import get_coordinates

logger = logging.getLogger(__name__)


@st.cache_resource(show_spinner=False)
def get_perplexity_service():
    """Retourne instance singleton Perplexity (cache)"""
    logger.info("[INFO] Initialisation Perplexity service...")
    try:
        service = get_perplexity_retriever()
        logger.info("[OK] Perplexity service initialisé")
        return service
    except Exception as e:
        logger.error(f"[ERROR] Exception Perplexity init: {e}")
        return None


def _build_property_map(properties: pd.DataFrame, center_lat: float, center_lon: float) -> folium.Map:
    """
    Construit une carte Folium avec marqueurs pour les biens en vente.

    Args:
        properties: DataFrame avec colonnes latitude, longitude, price, address, etc.
        center_lat: Latitude du bien à estimer (center)
        center_lon: Longitude du bien à estimer (center)

    Returns:
        Carte Folium interactive
    """
    # Créer la carte centrée sur le bien
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=13,
        tiles="OpenStreetMap"
    )

    # Ajouter marqueur pour le bien cible (bleu)
    folium.Marker(
        location=[center_lat, center_lon],
        popup="🏠 Bien à estimer",
        tooltip="Bien cible",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(m)

    # Déterminer les plages de prix pour la coloration
    if len(properties) > 0 and 'price' in properties.columns:
        price_min = properties['price'].min()
        price_max = properties['price'].max()
        price_range = price_max - price_min if price_max > price_min else 1
    else:
        price_min = price_max = price_range = 0

    # Ajouter marqueurs pour chaque bien (colorés par prix)
    for idx, row in properties.iterrows():
        if pd.isna(row.get('latitude')) or pd.isna(row.get('longitude')):
            continue

        # Déterminer couleur basée sur le prix
        if price_range > 0:
            price_ratio = (row['price'] - price_min) / price_range if 'price' in row else 0.5
        else:
            price_ratio = 0.5

        if price_ratio < 0.33:
            color = "green"
        elif price_ratio < 0.66:
            color = "orange"
        else:
            color = "red"

        # Construire popup avec infos
        popup_text = f"""
        <b>{row.get('address', 'N/A')}</b><br>
        <b>Prix:</b> {row.get('price', 'N/A'):,.0f}€<br>
        <b>Surface:</b> {row.get('surface', 'N/A')} m²<br>
        <b>Type:</b> {row.get('property_type', 'N/A')}<br>
        <b>Pièces:</b> {row.get('rooms', 'N/A')}<br>
        <b>Publication:</b> {row.get('publication_date', 'N/A')}<br>
        """

        if row.get('listing_url'):
            popup_text += f'<a href="{row["listing_url"]}" target="_blank">Voir l\'annonce</a>'

        folium.Marker(
            location=[row['latitude'], row['longitude']],
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=f"{row.get('address', 'N/A')} - {row.get('price', 'N/A')}€",
            icon=folium.Icon(color=color, icon="home"),
        ).add_to(m)

    return m


def _apply_filters(properties: pd.DataFrame, price_min: Optional[float], price_max: Optional[float],
                  publication_after: Optional[str]) -> pd.DataFrame:
    """
    Applique les filtres au DataFrame des biens.

    Args:
        properties: DataFrame à filtrer
        price_min: Prix minimum (ou None)
        price_max: Prix maximum (ou None)
        publication_after: Date minimale de publication (ou None)

    Returns:
        DataFrame filtré
    """
    filtered = properties.copy()

    if price_min is not None:
        filtered = filtered[filtered['price'] >= price_min]

    if price_max is not None:
        filtered = filtered[filtered['price'] <= price_max]

    if publication_after:
        try:
            filtered = filtered[filtered['publication_date'] >= publication_after]
        except Exception as e:
            logger.warning(f"[WARNING] Erreur filtrage date: {e}")

    return filtered


def _get_csv_download_link(df: pd.DataFrame) -> bytes:
    """
    Convertit un DataFrame en CSV téléchargeable.

    Args:
        df: DataFrame à exporter

    Returns:
        Bytes du fichier CSV
    """
    csv = StringIO()
    df.to_csv(csv, index=False, encoding='utf-8-sig')
    return csv.getvalue().encode('utf-8-sig')


def render():
    """
    Fonction principale pour afficher l'EPIC 2 : Comparables en Vente (Perplexity)
    Utilise les paramètres du bien saisi dans le formulaire principal.
    Se déclenche automatiquement quand le formulaire principal est soumis.
    """
    st.markdown("## 🏪 Comparables en Vente (Web)")
    st.markdown("Biens actuellement en vente trouvés via IA - Perplexity API")
    st.markdown("**🔄 Version refactorisée - Pas de sidebar - Recherche automatique**")

    # --- Vérification: bien_params dans session_state ---
    if 'bien_params' not in st.session_state or st.session_state['bien_params'] is None:
        st.info("""
        ℹ️ **Aucun bien saisie**

        Pour voir les comparables en vente, veuillez d'abord :
        1. Remplir le formulaire dans la barre latérale (onglet EPIC 1)
        2. Cliquer sur "🚀 Estimer"
        
        La recherche Perplexity se lancera automatiquement en arrière-plan.
        """)
        return

    bien_params = st.session_state['bien_params']
    
    # DEBUG: Afficher les clés de bien_params pour diagnostic
    logger.info(f"[DEBUG] bien_params keys: {list(bien_params.keys())}")
    logger.info(f"[DEBUG] bien_params city: {bien_params.get('city', 'NOT SET')}")
    logger.info(f"[DEBUG] bien_params postal_code: {bien_params.get('postal_code', 'NOT SET')}")
    logger.info(f"[DEBUG] bien_params formatted_address: {bien_params.get('formatted_address', 'NOT SET')}")
    
    # Affichage diagnostic dans l'UI (mode développeur)
    with st.expander("🔧 Diagnostic (développeur)", expanded=False):
        st.code(f"""
Clés disponibles dans bien_params: {list(bien_params.keys())}
City: {bien_params.get('city', '❌ NOT SET')}
Postal Code: {bien_params.get('postal_code', '❌ NOT SET')}
Formatted Address: {bien_params.get('formatted_address', '❌ NOT SET')}
Address: {bien_params.get('address', '❌ NOT SET')}
        """)

    # --- Initialisation Service Perplexity ---
    perplexity_service = get_perplexity_service()
    if perplexity_service is None:
        st.error("[ERROR] Service Perplexity non initialisé. Vérifiez configuration PERPLEXITY_API_KEY")
        return

    # --- Filtres dans la zone principale (pas dans sidebar) ---
    st.markdown("### 🔍 Paramètres de recherche")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        rayon_km = st.slider(
            "Rayon de recherche (km)",
            min_value=1,
            max_value=50,
            value=5,
            step=1,
            help="Rayon autour du bien",
            key="perplexity_rayon_km"
        )
    
    with col2:
        property_type_options = ["all", "apartment", "house", "studio", "townhouse"]
        property_type = st.selectbox(
            "Type de bien",
            options=property_type_options,
            index=0,
            help="Filtrer par type de bien",
            key="perplexity_property_type"
        )
    
    with col3:
        # Fourchette de prix compacte
        st.markdown("**Fourchette de prix**")
        price_col1, price_col2 = st.columns(2)
        with price_col1:
            price_min = st.number_input(
                "Min (€)",
                min_value=0,
                value=100000,
                step=50000,
                key="perplexity_price_min",
                label_visibility="collapsed"
            )
        with price_col2:
            price_max = st.number_input(
                "Max (€)",
                min_value=100000,
                value=1000000,
                step=50000,
                key="perplexity_price_max",
                label_visibility="collapsed"
            )
    
    # Date minimale de publication (optionnel)
    publication_after = st.date_input(
        "Annonces publiées après le (optionnel)",
        value=None,
        help="Laisser vide pour voir toutes les annonces",
        key="perplexity_publication_after"
    )
    
    st.markdown("---")

    # --- Détection de changement de paramètres pour éviter recherches répétées ---
    current_search_params = {
        "address": bien_params.get('address'),
        "city": bien_params.get('city'),
        "postal_code": bien_params.get('postal_code'),
        "rayon_km": rayon_km,
        "property_type": property_type,
        "price_min": price_min,
        "price_max": price_max,
    }
    
    last_search_params = st.session_state.get('last_perplexity_search_params')
    
    # Détecter si c'est un nouveau bien (adresse changée) ou juste des filtres modifiés
    is_new_property = (
        last_search_params is None or
        last_search_params.get('address') != current_search_params.get('address') or
        last_search_params.get('city') != current_search_params.get('city') or
        last_search_params.get('postal_code') != current_search_params.get('postal_code')
    )
    
    filters_changed = (
        last_search_params is not None and
        not is_new_property and
        last_search_params != current_search_params
    )
    
    # Bouton pour relancer manuellement si les filtres ont changé (mais pas le bien)
    if filters_changed and st.session_state.get('perplexity_search_completed'):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.info("⚠️ Les filtres de recherche ont changé. Cliquez sur le bouton pour relancer la recherche avec les nouveaux filtres.")
        with col2:
            manual_search = st.button("🔄 Relancer la recherche", use_container_width=True, type="primary", key="manual_perplexity_search")
            if manual_search:
                st.session_state['last_perplexity_search_params'] = None  # Force la recherche
                st.rerun()
    
    # Déclencher la recherche automatiquement si :
    # 1. C'est un nouveau bien (déclenchement depuis EPIC 1) - PRIORITÉ
    # 2. Il n'y a pas encore de résultats en cache pour ce bien
    should_search = (
        st.session_state.get('trigger_dvf_analysis', False) or  # Déclenchement automatique depuis EPIC 1
        is_new_property  # Nouveau bien = toujours rechercher
    )

    # --- Logique de recherche automatique ---
    logger.info(f"[DEBUG] should_search={should_search}, trigger_dvf_analysis={st.session_state.get('trigger_dvf_analysis', False)}, is_new_property={is_new_property}")
    
    if should_search:
        # Marquer les paramètres de recherche actuels
        st.session_state['last_perplexity_search_params'] = current_search_params
        # Réinitialiser le flag de déclenchement DVF pour éviter les recherches répétées
        if st.session_state.get('trigger_dvf_analysis'):
            logger.info("[INFO] Déclenchement automatique Perplexity depuis EPIC 1")
            st.session_state['trigger_dvf_analysis'] = False

        # Afficher spinner pendant recherche
        with st.spinner("⏳ Recherche sur le web via Perplexity (cela peut prendre 30-90 secondes)..."):
            try:
                # Construire la query pour Perplexity
                logger.info(f"[INFO] Recherche Perplexity: {bien_params['address']}")

                # Extraire ville et code postal depuis bien_params
                # Utilise les données extraites du géocodage Google (plus fiable)
                city = bien_params.get('city', None)
                postal_code = bien_params.get('postal_code', None)
                
                # Fallback: si pas de city/postal_code, parser l'adresse formatée
                if not city or not postal_code or city == 'Unknown' or postal_code == '00000':
                    import re
                    # Essayer d'abord formatted_address (format Google: "Rue, 74200 Ville, France")
                    formatted = bien_params.get('formatted_address', '')
                    if not formatted:
                        formatted = bien_params.get('address', '')
                    
                    logger.info(f"[DEBUG] Parsing adresse: {formatted}")
                    
                    # Pattern 1: "XXXXX Ville" (format Google)
                    match = re.search(r'(\d{5})\s+([^,]+)', formatted)
                    if match:
                        postal_code = match.group(1)
                        city = match.group(2).strip()
                        logger.info(f"[DEBUG] Pattern 1 match: city={city}, postal_code={postal_code}")
                    else:
                        # Pattern 2: "Ville, XXXXX" (format utilisateur)
                        match = re.search(r'([^,]+),\s*(\d{5})', formatted)
                        if match:
                            city = match.group(1).strip()
                            postal_code = match.group(2)
                            logger.info(f"[DEBUG] Pattern 2 match: city={city}, postal_code={postal_code}")
                        else:
                            # Pattern 3: Juste le code postal
                            match = re.search(r'(\d{5})', formatted)
                            if match:
                                postal_code = match.group(1)
                                # Extraire ville depuis les parties de l'adresse
                                parts = formatted.split(',')
                                for part in parts:
                                    part = part.strip()
                                    if part and not re.search(r'\d{5}', part) and part != 'France':
                                        city = part
                                        break
                                logger.info(f"[DEBUG] Pattern 3 match: city={city}, postal_code={postal_code}")
                    
                    # Fallback ultime si rien ne fonctionne
                    if not city or not postal_code:
                        logger.warning(f"[WARNING] Impossible d'extraire ville/CP de: {formatted}")
                        city = city or "Thonon-les-Bains"  # Default pour la région
                        postal_code = postal_code or "74200"
                
                logger.info(f"[INFO] Recherche: city={city}, postal_code={postal_code}")
                
                # Afficher les paramètres de recherche utilisés
                st.info(f"🔍 Recherche: **{city}** ({postal_code}) - Rayon: {rayon_km}km - Type: {property_type}")
                
                # Appel API asynchrone
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

                try:
                    results = loop.run_until_complete(
                        perplexity_service.search_properties_for_sale(
                            city=city,
                            postal_code=postal_code,
                            property_type=property_type,
                            price_min=price_min,
                            price_max=price_max,
                            radius_km=rayon_km,
                        )
                    )
                except Exception as api_error:
                    st.error(f"❌ Erreur lors de l'appel API Perplexity: {api_error}")
                    logger.error(f"API Error: {api_error}", exc_info=True)
                    loop.close()
                    return
                finally:
                    loop.close()

                if not results or len(results) == 0:
                    # Marquer que la recherche est terminée (même si vide)
                    st.session_state['perplexity_search_completed'] = True
                    st.session_state['perplexity_results'] = pd.DataFrame()  # DataFrame vide pour éviter recherches répétées
                    st.warning(f"""
⚠️ **Aucun bien trouvé** avec ces critères:
- Ville: {city}
- Code postal: {postal_code}
- Rayon: {rayon_km}km
- Type: {property_type}
- Prix: {price_min:,.0f}€ - {price_max:,.0f}€

💡 **Suggestions:**
- Vérifiez que la ville et le code postal sont corrects
- Augmentez le rayon de recherche
- Élargissez la fourchette de prix
- Vérifiez les logs de la console pour plus de détails
                    """)
                    return

                # Convertir en DataFrame
                results_df = pd.DataFrame(results)

                # Appliquer filtres supplémentaires
                if publication_after:
                    publication_after_str = publication_after.strftime("%Y-%m-%d")
                    results_df = _apply_filters(results_df, None, None, publication_after_str)

                st.success(f"✅ {len(results_df)} bien(s) trouvé(s)")

                # Stocker dans session_state
                st.session_state['perplexity_results'] = results_df
                st.session_state['perplexity_search_completed'] = True

            except Exception as e:
                st.error(f"[ERROR] Erreur recherche Perplexity: {e}")
                logger.error(f"Perplexity error: {e}", exc_info=True)
                st.session_state['perplexity_search_completed'] = False
                return
    
    # --- Indicateur de statut si recherche pas encore lancée ---
    if not should_search and st.session_state.get('perplexity_search_completed') is None:
        st.info("💡 La recherche Perplexity se lancera automatiquement lorsque vous cliquerez sur '🚀 Estimer' dans l'onglet EPIC 1.")
        return  # Ne pas afficher les résultats si la recherche n'a pas été lancée
    
    # --- Affichage des résultats (si existent) ---
    if st.session_state.get('perplexity_results') is not None:
        results_df = st.session_state['perplexity_results']

        if len(results_df) == 0:
            # Ne pas afficher de warning si on vient juste de faire une recherche (déjà affiché plus haut)
            if st.session_state.get('perplexity_search_completed'):
                return
            st.warning("⚠️ Aucun résultat à afficher.")
            return

        # --- TAB 1: Tableau des résultats ---
        tab1, tab2, tab3 = st.tabs(["📋 Tableau", "🗺️ Carte", "📊 Statistiques"])

        with tab1:
            st.markdown(f"### Résultats: {len(results_df)} bien(s)")

            # Formater le DataFrame pour affichage
            display_df = results_df.copy()

            # Formatter les colonnes
            if 'price' in display_df.columns:
                display_df['price'] = display_df['price'].apply(
                    lambda x: f"{x:,.0f}€" if pd.notna(x) else "N/A"
                )

            if 'surface' in display_df.columns:
                display_df['surface'] = display_df['surface'].apply(
                    lambda x: f"{x:.0f} m²" if pd.notna(x) else "N/A"
                )

            if 'listing_url' in display_df.columns:
                display_df['listing_url'] = display_df['listing_url'].apply(
                    lambda x: f'[Lien](http://{x})' if pd.notna(x) and x else "N/A"
                )

            # Afficher le tableau
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            # Bouton export CSV
            csv_data = _get_csv_download_link(results_df)
            st.download_button(
                label="📥 Télécharger CSV",
                data=csv_data,
                file_name=f"comparables_vente_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )

        # --- TAB 2: Carte ---
        with tab2:
            st.markdown(f"### Carte - {len(results_df)} biens")

            try:
                # Construire la carte
                m = _build_property_map(
                    results_df,
                    center_lat=bien_params['latitude'],
                    center_lon=bien_params['longitude']
                )

                # Afficher la carte
                st_folium(m, width=1200, height=600)

            except Exception as e:
                st.error(f"[ERROR] Erreur affichage carte: {e}")
                logger.error(f"Map error: {e}")

        # --- TAB 3: Statistiques ---
        with tab3:
            st.markdown(f"### Statistiques - {len(results_df)} biens")

            col1, col2, col3, col4 = st.columns(4)

            # Prix
            if 'price' in results_df.columns and results_df['price'].notna().any():
                with col1:
                    st.metric(
                        "Prix moyen",
                        f"{results_df['price'].mean():,.0f}€"
                    )

            # Surface
            if 'surface' in results_df.columns and results_df['surface'].notna().any():
                with col2:
                    st.metric(
                        "Surface moy.",
                        f"{results_df['surface'].mean():.0f} m²"
                    )

            # Pièces
            if 'rooms' in results_df.columns and results_df['rooms'].notna().any():
                with col3:
                    st.metric(
                        "Pièces moy.",
                        f"{results_df['rooms'].mean():.1f}"
                    )

            # Prix au m²
            if 'price' in results_df.columns and 'surface' in results_df.columns:
                results_df['price_per_m2'] = results_df['price'] / results_df['surface']
                with col4:
                    st.metric(
                        "Prix/m² moyen",
                        f"{results_df['price_per_m2'].mean():,.0f}€/m²"
                    )

            # Distribution par type
            st.markdown("---")
            if 'property_type' in results_df.columns:
                st.markdown("**Distribution par type**")
                type_dist = results_df['property_type'].value_counts()
                st.bar_chart(type_dist)

            # Distribution par prix
            if 'price' in results_df.columns:
                st.markdown("**Distribution des prix**")
                import plotly.express as px
                fig = px.histogram(results_df, x='price', nbins=20, title="Distribution des prix")
                fig.update_layout(xaxis_title="Prix (€)", yaxis_title="Nombre de biens")
                st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    render()
