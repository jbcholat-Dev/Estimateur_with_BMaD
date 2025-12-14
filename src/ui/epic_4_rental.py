#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EPIC 4: Méthode Additionnelle (Terrain + Construction) - Controller Streamlit
Story 4.1: Additional Valuation Method Form Input

Ce module implémente le formulaire de saisie pour la méthode de valorisation
additionnelle (maisons uniquement): terrain + coût de construction.
"""

import streamlit as st
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

def render() -> None:
    """
    Point d'entrée principal du controller EPIC 4.
    
    Affiche le formulaire pour la méthode additionnelle:
    - Saisie de la taille du terrain
    - Affichage des coefficients de vétusté et environnement
    - Bouton de recherche Perplexity pour prix terrain et coûts construction
    
    AC1: Form renders ONLY if bien_params.property_type == 'Maison'
    AC3: If property_type != 'Maison': display info message
    AC4: Form persists across tab switches via st.session_state
    """
    # Récupérer bien_params depuis session_state (partagé par EPIC 1)
    bien_params: Optional[Dict] = st.session_state.get('bien_params')
    
    # Vérifier si bien_params existe
    if bien_params is None:
        st.info("💡 Commencez par saisir un bien dans l'onglet DVF+ (EPIC 1)")
        logger.debug("bien_params is None - showing info message")
        return
    
    # Récupérer le type de bien (Note: le formulaire EPIC 1 utilise 'type_bien', pas 'property_type')
    type_bien = bien_params.get('type_bien', '')
    city = bien_params.get('city', 'N/A')
    
    logger.debug(f"Property type: {type_bien}")
    
    # AC3: Si ce n'est pas une maison, afficher message d'info et retourner
    if type_bien != 'Maison':
        st.info("🏠 Méthode additionnelle réservée aux maisons")
        logger.info(f"[INFO] Property type '{type_bien}' - additional method not applicable")
        return
    
    # AC1: Formulaire pour les maisons uniquement
    logger.info(f"[OK] Additional method form rendered for {city}")
    
    with st.sidebar:
        st.markdown("### 🏡 Méthode Additionnelle")
        st.markdown("*Terrain + Construction*")
        
        # Note explicative (AC2)
        st.write("📝 Les prix au m² et coûts de construction seront recherchés automatiquement via Perplexity")
        
        st.markdown("---")
        
        # Récupérer valeurs pré-remplies depuis bien_params
        # Note: Les noms de champs dans le formulaire EPIC 1 sont différents de la spec story
        default_terrain_size = bien_params.get('terrain_size', 500)
        # coeff_vetuste est un multiplicateur (0.5 à 1.0), on le convertit en % de dépréciation
        coeff_vetuste = bien_params.get('coeff_vetuste', 1.0)
        vetuste_pct = int((1.0 - coeff_vetuste) * 100)  # Ex: 0.8 -> 20%
        # coeff_environnement est un multiplicateur (0.8 à 1.2), on le convertit en % d'ajustement
        coeff_env = bien_params.get('coeff_environnement', 1.0)
        environnement_pct = int((coeff_env - 1.0) * 100)  # Ex: 1.10 -> +10%
        
        # AC2 & AC5: Terrain Size input avec validation (> 0 et < 100,000)
        # Note: max_value=99999 car AC5 spécifie "< 100,000" (strictly less than)
        DEFAULT_TERRAIN_SIZE = 500  # Valeur par défaut raisonnable pour terrain maison
        terrain_size = st.number_input(
            "🌳 Taille du terrain (m²)",
            min_value=1,
            max_value=99999,
            value=int(default_terrain_size) if default_terrain_size else DEFAULT_TERRAIN_SIZE,
            step=10,
            help="Surface du terrain en mètres carrés (entre 1 et 99 999 m²)",
            key="epic4_terrain_size"
        )
        
        # Persister dans session_state (AC4)
        if 'epic4_form_data' not in st.session_state:
            st.session_state['epic4_form_data'] = {}
        st.session_state['epic4_form_data']['terrain_size'] = terrain_size
        
        st.markdown("---")
        
        # AC2: Affichage des coefficients (read-only) avec st.metric
        st.markdown("#### 📊 Coefficients Appliqués")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                label="Vétusté",
                value=f"-{vetuste_pct}%",
                help="Dépréciation liée à l'état du bien (calculé depuis coefficient vétusté)"
            )
        
        with col2:
            # Afficher + ou - selon le signe
            env_prefix = "+" if environnement_pct >= 0 else ""
            st.metric(
                label="Environnement",
                value=f"{env_prefix}{environnement_pct}%",
                help="Ajustement lié à l'environnement (localisation, vue, etc.)"
            )
        
        st.markdown("---")
        
        # AC2: Bouton de recherche Perplexity
        search_clicked = st.button(
            "🔍 Rechercher Prix Terrain & Coûts Construction",
            type="primary",
            use_container_width=True,
            key="epic4_search_button"
        )
        
        if search_clicked:
            st.session_state['epic4_search_triggered'] = True
            logger.info(f"[OK] Search triggered for terrain/construction costs in {city}")
            st.info("🔄 Recherche en cours... (fonctionnalité Story 4.2)")



