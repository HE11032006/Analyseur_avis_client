"""
Tests pour Hybrid Analyzer
===========================

Stratégie :
- Tests de chaque stratégie (fallback, weighted, confidence)
- Tests robustesse (analyseurs indisponibles)
- Tests combinaison des scores
- Tests cas réels
"""

import pytest
from unittest.mock import Mock, patch

from src.core.analyseur_sentiment.hybrid_analyzer import (
    HybridAnalyzer,
    HybridStrategy
)
from src.core.analyseur_sentiment.analyzer import AnalysisError



# FIXTURES


@pytest.fixture
def fallback_analyzer():
    """Hybrid analyzer avec stratégie fallback"""
    return HybridAnalyzer(strategy="fallback")


@pytest.fixture
def weighted_analyzer():
    """Hybrid analyzer avec stratégie weighted"""
    return HybridAnalyzer(strategy="weighted")


@pytest.fixture
def confidence_analyzer():
    """Hybrid analyzer avec stratégie confidence"""
    return HybridAnalyzer(strategy="confidence")



# TESTS INITIALISATION


def test_hybrid_initialization_fallback():
    """Test initialisation avec stratégie fallback"""
    analyzer = HybridAnalyzer(strategy="fallback")
    
    assert analyzer.strategy == HybridStrategy.FALLBACK
    assert analyzer.get_name() == "HybridAnalyzer"
    assert analyzer.is_available() is True


def test_hybrid_initialization_weighted():
    """Test initialisation avec stratégie weighted"""
    analyzer = HybridAnalyzer(strategy="weighted")
    
    assert analyzer.strategy == HybridStrategy.WEIGHTED


def test_hybrid_initialization_confidence():
    """Test initialisation avec stratégie confidence"""
    analyzer = HybridAnalyzer(strategy="confidence")
    
    assert analyzer.strategy == HybridStrategy.CONFIDENCE


def test_hybrid_initialization_invalid_strategy():
    """Test qu'une stratégie invalide utilise fallback par défaut"""
    analyzer = HybridAnalyzer(strategy="invalid_strategy")
    
    # Devrait fallback vers stratégie par défaut
    assert analyzer.strategy == HybridStrategy.FALLBACK


def test_hybrid_has_at_least_one_analyzer():
    """Test qu'au moins un analyseur est disponible"""
    analyzer = HybridAnalyzer()
    
    available = analyzer.get_available_analyzers()
    assert len(available) > 0



# TESTS STRATÉGIE FALLBACK


def test_fallback_uses_transformer_first(fallback_analyzer):
    """Test que fallback utilise Transformers en priorité"""
    text = "Super produit!"
    result = fallback_analyzer.analyze(text, "fr")
    
    assert 'strategy' in result
    assert result['strategy'] == 'fallback'
    assert 'analyzers_used' in result
    
    # Si Transformers disponible, devrait l'utiliser
    if fallback_analyzer.transformer_available:
        assert 'TransformerAnalyzer' in result['analyzers_used']


def test_fallback_uses_vader_if_transformer_fails(fallback_analyzer):
    """Test que fallback utilise VADER si Transformers échoue"""
    # Simule l'échec de Transformers
    original_transformer = fallback_analyzer.transformer
    fallback_analyzer.transformer_available = False
    
    text = "Great product!"
    result = fallback_analyzer.analyze(text, "en")
    
    # Devrait utiliser VADER
    assert 'VADERAnalyzer' in result['analyzers_used']
    assert result['fallback_triggered'] is True
    
    # Restaure
    fallback_analyzer.transformer_available = original_transformer is not None


def test_fallback_analyzes_french_text(fallback_analyzer):
    """Test analyse texte français avec fallback"""
    text = "Excellent produit! Je recommande."
    result = fallback_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'
    assert 'analyzers_used' in result


def test_fallback_analyzes_english_text(fallback_analyzer):
    """Test analyse texte anglais avec fallback"""
    text = "Amazing product! Highly recommended."
    result = fallback_analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'



# TESTS STRATÉGIE WEIGHTED


def test_weighted_combines_both_analyzers(weighted_analyzer):
    """Test que weighted utilise les deux analyseurs"""
    # Skip si un des deux n'est pas disponible
    if not (weighted_analyzer.transformer_available and weighted_analyzer.vader_available):
        pytest.skip("Nécessite Transformers et VADER disponibles")
    
    text = "Super produit!"
    result = weighted_analyzer.analyze(text, "fr")
    
    assert result['strategy'] == 'weighted'
    assert len(result['analyzers_used']) >= 1
    
    # Devrait avoir les résultats individuels
    if len(result['analyzers_used']) == 2:
        assert 'individual_results' in result
        assert 'weights' in result


def test_weighted_score_is_average(weighted_analyzer):
    """Test que le score weighted est une moyenne pondérée"""
    if not (weighted_analyzer.transformer_available and weighted_analyzer.vader_available):
        pytest.skip("Nécessite les deux analyseurs")
    
    text = "Great product!"
    result = weighted_analyzer.analyze(text, "en")
    
    if 'individual_results' in result:
        trans_score = result['individual_results']['transformer']['score']
        vader_score = result['individual_results']['vader']['score']
        
        expected_score = (
            trans_score * weighted_analyzer.transformer_weight +
            vader_score * weighted_analyzer.vader_weight
        )
        
        assert abs(result['score'] - expected_score) < 0.01


def test_weighted_analyzes_positive_text(weighted_analyzer):
    """Test weighted avec texte positif"""
    text = "Excellent! J'adore!"
    result = weighted_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'


def test_weighted_analyzes_negative_text(weighted_analyzer):
    """Test weighted avec texte négatif"""
    text = "Terrible! Très déçu."
    result = weighted_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'NÉGATIF'



# TESTS STRATÉGIE CONFIDENCE


def test_confidence_selects_most_confident(confidence_analyzer):
    """Test que confidence sélectionne le plus confiant"""
    if not (confidence_analyzer.transformer_available and confidence_analyzer.vader_available):
        pytest.skip("Nécessite les deux analyseurs")
    
    text = "Super produit!"
    result = confidence_analyzer.analyze(text, "fr")
    
    assert result['strategy'] == 'confidence'
    assert 'selected_by' in result
    assert len(result['analyzers_used']) == 1


def test_confidence_prefers_transformer_on_tie(confidence_analyzer):
    """Test que confidence privilégie Transformers si confiances similaires"""
    if not confidence_analyzer.transformer_available:
        pytest.skip("Nécessite Transformers")
    
    text = "Good product."
    result = confidence_analyzer.analyze(text, "en")
    
    # Devrait avoir métadonnées de sélection
    assert 'selected_by' in result


def test_confidence_analyzes_text(confidence_analyzer):
    """Test que confidence analyse correctement"""
    text = "Excellent produit!"
    result = confidence_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] in ['POSITIF', 'NÉGATIF', 'NEUTRE']
    assert 'confidence' in result



# TESTS VALIDATION & ERREURS


def test_analyze_empty_text_raises_error(fallback_analyzer):
    """Test que texte vide lève ValueError"""
    with pytest.raises(ValueError):
        fallback_analyzer.analyze("", "fr")


def test_analyze_none_raises_error(fallback_analyzer):
    """Test que None lève ValueError"""
    with pytest.raises(ValueError):
        fallback_analyzer.analyze(None, "fr")



# TESTS STRUCTURE RÉSULTAT


def test_result_has_required_fields(fallback_analyzer):
    """Test que le résultat a les champs obligatoires"""
    result = fallback_analyzer.analyze("Test", "en")
    
    required_fields = [
        'score', 'sentiment', 'confidence', 'analyzer',
        'strategy', 'analyzers_used'
    ]
    
    for field in required_fields:
       assert field in result, f"Champ manquant : {field}"


def test_score_range(fallback_analyzer):
    """Test que le score est dans la bonne plage"""
    result = fallback_analyzer.analyze("Test", "en")
    assert -1 <= result['score'] <= 1


def test_confidence_range(fallback_analyzer):
    """Test que la confiance est entre 0 et 1"""
    result = fallback_analyzer.analyze("Test", "en")
    assert 0 <= result['confidence'] <= 1



# TESTS CAS RÉELS


def test_real_world_french_positive(fallback_analyzer):
    """Test avec vrai avis positif français"""
    text = (
        "Excellent produit! Je suis très satisfait de mon achat. "
        "La qualité est au rendez-vous et la livraison a été rapide. "
        "Je recommande vivement!"
    )
    result = fallback_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['confidence'] > 0.5


def test_real_world_french_negative(fallback_analyzer):
    """Test avec vrai avis négatif français"""
    text = (
        "Très déçu de cet achat. Le produit est arrivé endommagé et "
        "le service client ne répond pas. Je ne recommande absolument pas."
    )
    result = fallback_analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'NÉGATIF'


def test_real_world_english_positive(fallback_analyzer):
    """Test avec vrai avis positif anglais"""
    text = (
        "Amazing product! I'm very satisfied with my purchase. "
        "The quality is excellent and delivery was fast. "
        "Highly recommend!"
    )
    result = fallback_analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'


def test_real_world_english_negative(fallback_analyzer):
    """Test avec vrai avis négatif anglais"""
    text = (
        "Very disappointed with this purchase. The product arrived damaged "
        "and customer service doesn't respond. Would not recommend at all."
    )
    result = fallback_analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NÉGATIF'



# TESTS MÉTHODES UTILITAIRES


def test_get_name(fallback_analyzer):
    """Test méthode get_name()"""
    assert fallback_analyzer.get_name() == "HybridAnalyzer"


def test_is_available(fallback_analyzer):
    """Test méthode is_available()"""
    assert fallback_analyzer.is_available() is True


def test_get_available_analyzers(fallback_analyzer):
    """Test récupération des analyseurs disponibles"""
    available = fallback_analyzer.get_available_analyzers()
    
    assert isinstance(available, list)
    assert len(available) > 0


def test_repr(fallback_analyzer):
    """Test __repr__"""
    repr_str = repr(fallback_analyzer)
    
    assert 'HybridAnalyzer' in repr_str
    assert 'strategy' in repr_str