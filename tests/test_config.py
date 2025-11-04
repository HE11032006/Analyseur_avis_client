"""
Tests pour le module de configuration
"""

import pytest
from src.config.settings import Config, ConfigurationError, get_config


def test_config_singleton():
    """Test que Config est bien un Singleton"""
    config1 = Config()
    config2 = Config()
    
    # Les deux instances doivent être identiques
    assert config1 is config2


def test_config_loads_successfully():
    """Test que la configuration se charge correctement"""
    config = Config()
    
    # Vérifie que des clés importantes existent
    assert config.get("sentiment.thresholds.positive") == 0.05
    assert config.get("transformers.french.model_name") == "tblard/tf-allocine"


def test_config_get_with_default():
    """Test que get() retourne la valeur par défaut si clé manquante"""
    config = Config()
    
    value = config.get("cle.qui.nexiste.pas", default="défaut")
    assert value == "défaut"


def test_config_get_nested_value():
    """Test l'accès aux valeurs imbriquées"""
    config = Config()
    
    # Accès direct
    thresholds = config.get("sentiment.thresholds")
    assert isinstance(thresholds, dict)
    assert "positive" in thresholds


def test_get_config_shortcut():
    """Test la fonction raccourci get_config()"""
    value = get_config("sentiment.primary_analyzer")
    assert value in ["transformer", "vader", "hybrid"]


def test_config_validation():
    """Test que la validation détecte les configs invalides"""
    # TODO: Tester avec un fichier de config invalide
    pass