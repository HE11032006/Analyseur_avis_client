"""
Tests pour le détecteur de langue
"""

import pytest
from src.core.utils.language_detector import (
    LanguageDetector,
    LanguageDetectionError
)


@pytest.fixture
def detector():
    """Fixture qui crée un détecteur pour chaque test"""
    return LanguageDetector()


def test_detector_initialization(detector):
    """Test que le détecteur s'initialise correctement"""
    assert detector.default_language == "fr"
    assert "fr" in detector.supported_languages
    assert "en" in detector.supported_languages


def test_detect_french_text(detector):
    """Test détection de texte français"""
    text = "Bonjour, ceci est un texte en français. Comment allez-vous aujourd'hui ?"
    result = detector.detect(text)
    
    assert result['language'] == 'fr'
    assert result['is_supported'] is True
    assert result['fallback_used'] is False
    assert result['confidence'] > 0.8


def test_detect_english_text(detector):
    """Test détection de texte anglais"""
    text = "Hello, this is a text in English. How are you doing today?"
    result = detector.detect(text)
    
    assert result['language'] == 'en'
    assert result['is_supported'] is True
    assert result['fallback_used'] is False


def test_detect_short_text(detector):
    """Test avec texte très court (< 3 caractères)"""
    text = "OK"
    result = detector.detect(text)
    
    # Doit utiliser la langue par défaut
    assert result['language'] == 'fr'  # default
    assert result['fallback_used'] is True
    assert result['confidence'] < 0.8


def test_detect_empty_text_raises_error(detector):
    """Test qu'un texte vide lève une exception"""
    with pytest.raises(LanguageDetectionError):
        detector.detect("")


def test_detect_none_raises_error(detector):
    """Test que None lève une exception"""
    with pytest.raises(LanguageDetectionError):
        detector.detect(None)


def test_is_french_helper(detector):
    """Test la méthode helper is_french()"""
    assert detector.is_french("Ceci est un texte en français") is True
    assert detector.is_french("This is English text") is False

# def test_detect_empty_text_returns_neutral(detector):
#     """Test qu'un texte vide retourne NEUTRE"""
#     result = detector.detect("")
#     assert result['language'] == "neutre"
#     assert result['confidence'] == 0.0
#     assert result['fallback_used'] is True

# def test_detect_space_text_returns_neutral(detector):
#     """Test qu'un texte avec uniquement des espaces retourne NEUTRE"""
#     result = detector.detect("    ")
#     assert result['language'] == "neutre"
#     assert result['confidence'] == 0.0
#     assert result['fallback_used'] is True



def test_is_english_helper(detector):
    """Test la méthode helper is_english()"""
    assert detector.is_english("This is English text") is True
    assert detector.is_english("Ceci est français") is False


def test_get_language_name(detector):
    """Test conversion code → nom"""
    assert detector.get_language_name('fr') == 'Français'
    assert detector.get_language_name('en') == 'English'
    assert detector.get_language_name('de') == 'DE'  # Langue non mappée


def test_mixed_language_text(detector):
    """Test avec texte mixte français/anglais"""
    # Devrait détecter la langue dominante
    text = "Hello bonjour comment are you ça va bien merci"
    result = detector.detect(text)
    
    # Doit détecter l'une des deux langues supportées
    assert result['language'] in ['fr', 'en']


def test_text_with_numbers_and_symbols(detector):
    """Test avec texte contenant chiffres et symboles"""
    text = "Prix: 29.99€ - Livraison gratuite! 🚚"
    result = detector.detect(text)
    
    # Devrait quand même détecter la langue malgré les symboles
    assert result['language'] == 'fr'


def test_real_world_french_review(detector):
    """Test avec un vrai avis client en français"""
    text = (
        "Excellent produit ! Je suis très satisfait de mon achat. "
        "La qualité est au rendez-vous et la livraison a été rapide. "
        "Je recommande vivement ce vendeur."
    )
    result = detector.detect(text)
    
    assert result['language'] == 'fr'
    assert result['confidence'] > 0.9


def test_real_world_english_review(detector):
    """Test avec un vrai avis client en anglais"""
    text = (
        "Amazing product! I'm very satisfied with my purchase. "
        "The quality is excellent and the delivery was fast. "
        "I highly recommend this seller."
    )
    result = detector.detect(text)
    
    assert result['language'] == 'en'
    assert result['confidence'] > 0.9

