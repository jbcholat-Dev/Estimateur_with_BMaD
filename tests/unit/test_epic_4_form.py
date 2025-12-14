#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests unitaires pour EPIC 4.1: Additional Valuation Method Form Input.
Story: 4-1-additional-valuation-method-form-input
"""

import pytest
from unittest.mock import MagicMock, patch
import sys


# Mock streamlit before importing the module
@pytest.fixture(autouse=True)
def mock_streamlit():
    """Mock streamlit module for all tests"""
    mock_st = MagicMock()
    mock_st.session_state = {}
    
    # Mock sidebar context manager
    mock_st.sidebar = MagicMock()
    mock_st.sidebar.__enter__ = MagicMock(return_value=mock_st.sidebar)
    mock_st.sidebar.__exit__ = MagicMock(return_value=False)
    
    # Mock columns to return 2 mock column context managers
    mock_col1 = MagicMock()
    mock_col1.__enter__ = MagicMock(return_value=mock_col1)
    mock_col1.__exit__ = MagicMock(return_value=False)
    mock_col2 = MagicMock()
    mock_col2.__enter__ = MagicMock(return_value=mock_col2)
    mock_col2.__exit__ = MagicMock(return_value=False)
    mock_st.columns.return_value = [mock_col1, mock_col2]
    
    with patch.dict(sys.modules, {'streamlit': mock_st}):
        yield mock_st


class TestEpic4FormRendering:
    """Tests pour le rendu conditionnel du formulaire EPIC 4"""

    def test_form_renders_for_maison(self, mock_streamlit):
        """AC1: Form renders ONLY if bien_params.type_bien == 'Maison'"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.85,
                'coeff_environnement': 1.05,
                'city': 'Thonon-les-Bains'
            }
        }
        
        # Force reimport with mocked streamlit
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Form should render - number_input called for terrain_size
        mock_streamlit.number_input.assert_called()
        # Info message for non-Maison should NOT be called with specific text
        info_calls = [str(call) for call in mock_streamlit.info.call_args_list]
        assert not any("Méthode additionnelle réservée aux maisons" in c for c in info_calls)

    def test_form_hidden_for_appartement(self, mock_streamlit):
        """AC3: If type_bien != 'Maison': display info message"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Appartement',
                'city': 'Thonon-les-Bains'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Info message should be displayed
        mock_streamlit.info.assert_called()
        call_args = str(mock_streamlit.info.call_args)
        assert "Méthode additionnelle réservée aux maisons" in call_args

    def test_terrain_size_prefill_from_bien_params(self, mock_streamlit):
        """AC2: Pre-fill terrain_size from bien_params['terrain_size'] if available"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 750,
                'coeff_vetuste': 0.90,
                'coeff_environnement': 1.0,
                'city': 'Annemasse'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Check that number_input was called with pre-filled value
        calls = mock_streamlit.number_input.call_args_list
        terrain_call = None
        for call in calls:
            if 'terrain' in str(call).lower():
                terrain_call = call
                break
        
        assert terrain_call is not None, "terrain_size input should be rendered"
        # Value should be pre-filled with 750
        assert '750' in str(terrain_call) or terrain_call.kwargs.get('value') == 750


class TestTerrainSizeValidation:
    """Tests pour la validation de la taille du terrain"""

    def test_terrain_size_must_be_positive(self, mock_streamlit):
        """AC5: Terrain size input validates > 0"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 0,
                'coeff_vetuste': 0.90,
                'coeff_environnement': 1.0,
                'city': 'Test'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Verify min_value is set to >= 1
        calls = mock_streamlit.number_input.call_args_list
        for call in calls:
            if 'terrain' in str(call).lower():
                kwargs = call.kwargs if hasattr(call, 'kwargs') else {}
                min_val = kwargs.get('min_value')
                if min_val is None and len(call) > 1 and isinstance(call[1], dict):
                    min_val = call[1].get('min_value')
                assert min_val is not None and min_val >= 1

    def test_terrain_size_max_100000(self, mock_streamlit):
        """AC5: Terrain size input validates < 100,000 m²"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.90,
                'coeff_environnement': 1.0,
                'city': 'Test'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Verify max_value is set to <= 100,000
        calls = mock_streamlit.number_input.call_args_list
        for call in calls:
            if 'terrain' in str(call).lower():
                kwargs = call.kwargs if hasattr(call, 'kwargs') else {}
                max_val = kwargs.get('max_value')
                if max_val is None and len(call) > 1 and isinstance(call[1], dict):
                    max_val = call[1].get('max_value')
                assert max_val is not None and max_val <= 99999


class TestFormBienParamsAbsent:
    """Tests quand bien_params est absent"""

    def test_info_message_when_no_bien_params(self, mock_streamlit):
        """Affiche message d'info si bien_params est None"""
        mock_streamlit.session_state = {}
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Should display info message to fill form in EPIC 1
        mock_streamlit.info.assert_called()


class TestCoefficientDisplay:
    """Tests pour l'affichage des coefficients"""

    def test_vetuste_coefficient_displayed(self, mock_streamlit):
        """AC2: Display coeff_vetuste as read-only (converted to %)"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.75,  # 25% depreciation
                'coeff_environnement': 0.90,  # -10%
                'city': 'Test'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Check metric was called (for coefficient display)
        assert mock_streamlit.metric.called

    def test_environnement_coefficient_displayed(self, mock_streamlit):
        """AC2: Display coeff_environnement as read-only (converted to %)"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.85,
                'coeff_environnement': 1.10,  # +10%
                'city': 'Test'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Check metric was called (for coefficient display)
        assert mock_streamlit.metric.called


class TestFormButton:
    """Tests pour le bouton de recherche"""

    def test_search_button_rendered(self, mock_streamlit):
        """AC2: Button 'Rechercher Prix Terrain & Coûts Construction' exists"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.85,
                'coeff_environnement': 1.05,
                'city': 'Test'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        render()
        
        # Check button was created with correct text
        mock_streamlit.button.assert_called()
        calls = [str(c) for c in mock_streamlit.button.call_args_list]
        has_search_button = any(
            'Rechercher' in c and ('Terrain' in c or 'Construction' in c)
            for c in calls
        )
        assert has_search_button, f"Search button not found in calls: {calls}"


class TestLogging:
    """Tests pour le logging"""

    def test_render_completes_without_error_for_maison(self, mock_streamlit):
        """Verify render() completes successfully for Maison property type"""
        mock_streamlit.session_state = {
            'bien_params': {
                'type_bien': 'Maison',
                'terrain_size': 500,
                'coeff_vetuste': 0.85,
                'coeff_environnement': 1.05,
                'city': 'Thonon-les-Bains'
            }
        }
        
        if 'src.ui.epic_4_rental' in sys.modules:
            del sys.modules['src.ui.epic_4_rental']
        
        from src.ui.epic_4_rental import render
        
        # render() should complete without raising any exceptions
        # This validates the full code path for Maison properties
        render()
        
        # Verify form components were rendered
        mock_streamlit.number_input.assert_called()
        mock_streamlit.metric.assert_called()
        mock_streamlit.button.assert_called()
