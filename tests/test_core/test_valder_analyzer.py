"""
Tests pour VADER Analyzer
==========================

Stratégie :
- Tests fonctionnels (analyse réelle)
- Tests cas limites
- Tests comparaison avec résultats connus
- Tests gestion d'erreurs
"""

import pytest
from src.core.analyseur_sentiment.vader_analyzer import VADERAnalyzer
from src.core.analyseur_sentiment.analyzer import PredictionError



# FIXTURES


@pytest.fixture
def analyzer():
    """Fixture créant un VADERAnalyzer"""
    return VADERAnalyzer()



# TESTS INITIALISATION


def test_vader_initialization():
    """Test que VADER s'initialise correctement"""
    analyzer = VADERAnalyzer()
    
    assert analyzer.vader is not None
    assert analyzer.get_name() == "VADER"
    assert analyzer.is_available() is True


def test_vader_initialization_with_custom_config():
    """Test initialisation avec config personnalisée"""
    config = {
        'positive_threshold': 0.1,
        'negative_threshold': -0.1
    }
    analyzer = VADERAnalyzer(config)
    
    assert analyzer.config['positive_threshold'] == 0.1



# TESTS ANALYSE - CAS POSITIFS


def test_analyze_positive_text(analyzer):
    """Test analyse texte clairement positif"""
    text = "This product is absolutely amazing! I love it!"
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['score'] > 0
    assert result['confidence'] > 0.5
    assert result['analyzer'] == 'VADER'


def test_analyze_very_positive_text(analyzer):
    """Test texte très positif avec emphase"""
    text = "AMAZING!!! This is the BEST product ever!!! Love love love it!!!"
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['score'] > 0.5  # Score très élevé
    assert result['confidence'] > 0.7


def test_analyze_positive_with_emojis(analyzer):
    """Test que VADER gère les emojis positifs"""
    text = "Great product! 😀😃😄"
    result = analyzer.analyze(text, "en")
    
    # VADER devrait détecter le positif
    assert result['sentiment'] in ['POSITIF', 'NEUTRE']  # Emojis pas toujours bien gérés



# TESTS ANALYSE - CAS NÉGATIFS


def test_analyze_negative_text(analyzer):
    """Test analyse texte clairement négatif"""
    text = "This is terrible! Worst product ever. Very disappointed."
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NÉGATIF'
    assert result['score'] < 0
    assert result['confidence'] > 0.5


def test_analyze_very_negative_text(analyzer):
    """Test texte très négatif"""
    text = "Horrible!!! Awful quality! Terrible service! NEVER AGAIN!!!"
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NÉGATIF'
    assert result['score'] < -0.5
    assert result['confidence'] > 0.7


def test_analyze_negative_with_negation(analyzer):
    """Test que VADER gère la négation"""
    text = "This is not good. I don't like it at all."
    result = analyzer.analyze(text, "en")
    
    # VADER devrait détecter "not good" comme négatif
    assert result['sentiment'] == 'NÉGATIF'



# TESTS ANALYSE - CAS NEUTRES


def test_analyze_neutral_text(analyzer):
    """Test texte neutre"""
    text = "This is a product. It exists. I bought it."
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NEUTRE'
    assert abs(result['score']) < 0.3


def test_analyze_mixed_sentiment(analyzer):
    """Test texte avec sentiment mixte"""
    text = "Good quality but terrible service. Happy with product, disappointed with company."
    result = analyzer.analyze(text, "en")
    
    # Score devrait être proche de 0 (sentiments s'annulent)
    assert abs(result['score']) < 0.5



# TESTS FEATURES VADER SPÉCIFIQUES


def test_vader_handles_caps(analyzer):
    """Test que VADER détecte l'emphase des MAJUSCULES"""
    text_normal = "This is good"
    text_caps = "This is GOOD"
    text_all_caps = "THIS IS GOOD"
    
    result_normal = analyzer.analyze(text_normal, "en")
    result_caps = analyzer.analyze(text_caps, "en")
    result_all_caps = analyzer.analyze(text_all_caps, "en")
    
    # Majuscules devraient augmenter le score
    assert result_caps['score'] > result_normal['score']
    assert result_all_caps['score'] > result_normal['score']


def test_vader_handles_exclamation(analyzer):
    """Test que VADER détecte l'emphase des !!!"""
    text_normal = "This is good"
    text_exclaim = "This is good!"
    text_multiple = "This is good!!!"
    
    result_normal = analyzer.analyze(text_normal, "en")
    result_exclaim = analyzer.analyze(text_exclaim, "en")
    result_multiple = analyzer.analyze(text_multiple, "en")
    
    # Exclamations devraient augmenter le score
    assert result_exclaim['score'] >= result_normal['score']
    assert result_multiple['score'] >= result_exclaim['score']


def test_vader_handles_but(analyzer):
    """Test que VADER gère le 'but' (contraste)"""
    text = "The product is good but the service is terrible"
    result = analyzer.analyze(text, "en")
    
    # VADER devrait privilégier ce qui suit "but"
    # Donc devrait être négatif ou neutre
    assert result['sentiment'] in ['NÉGATIF', 'NEUTRE']



# TESTS LIMITATIONS VADER


def test_vader_limitation_french_text(analyzer, caplog):
    """Test que VADER prévient pour texte français"""
    text = "Ce produit est super!"
    result = analyzer.analyze(text, "fr")
    
    # Devrait logger un warning
    assert "optimisé pour l'anglais" in caplog.text
    
    # Résultat probablement peu fiable
    # On teste juste qu'il ne crash pas
    assert 'sentiment' in result


def test_vader_limitation_sarcasm(analyzer):
    """Test limitation : VADER ne détecte pas bien le sarcasme"""
    text = "Oh great, another broken product. Just what I needed."
    result = analyzer.analyze(text, "en")
    
    # VADER pourrait rater le sarcasme (détecter "great" comme positif)
    # Ce test documente la limitation, pas un échec
    # On vérifie juste qu'il retourne quelque chose
    assert result['sentiment'] in ['POSITIF', 'NÉGATIF', 'NEUTRE']



# TESTS VALIDATION & ERREURS


def test_analyze_empty_text_raises_error(analyzer):
    """Test que texte vide lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze("", "en")


def test_analyze_none_raises_error(analyzer):
    """Test que None lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze(None, "en")


def test_analyze_whitespace_only_raises_error(analyzer):
    """Test que espaces seuls lèvent ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze("   ", "en")



# TESTS STRUCTURE RÉSULTAT


def test_analyze_result_structure(analyzer):
    """Test que le résultat a la bonne structure"""
    text = "This is great!"
    result = analyzer.analyze(text, "en")
    
    # Clés obligatoires
    assert 'score' in result
    assert 'sentiment' in result
    assert 'confidence' in result
    assert 'analyzer' in result
    assert 'language' in result
    
    # Clé spécifique VADER
    assert 'raw_scores' in result
    assert 'compound' in result['raw_scores']
    assert 'pos' in result['raw_scores']
    assert 'neg' in result['raw_scores']
    assert 'neu' in result['raw_scores']


def test_analyze_score_range(analyzer):
    """Test que le score est dans la bonne plage"""
    text = "This is good"
    result = analyzer.analyze(text, "en")
    
    # VADER compound score entre -1 et 1
    assert -1 <= result['score'] <= 1


def test_analyze_confidence_range(analyzer):
    """Test que la confiance est entre 0 et 1"""
    text = "This is amazing!"
    result = analyzer.analyze(text, "en")
    
    assert 0 <= result['confidence'] <= 1



# TESTS MÉTHODES UTILITAIRES


def test_is_available(analyzer):
    """Test méthode is_available()"""
    assert analyzer.is_available() is True


def test_get_name(analyzer):
    """Test méthode get_name()"""
    assert analyzer.get_name() == "VADER"


def test_repr(analyzer):
    """Test __repr__"""
    repr_str = repr(analyzer)
    assert 'VADERAnalyzer' in repr_str
    assert 'thresholds' in repr_str



# TESTS COMPARAISON (Résultats connus)


def test_vader_known_results():
    """Test avec résultats VADER connus de la documentation"""
    analyzer = VADERAnalyzer()
    
    # Exemples de la doc VADER
    test_cases = [
        ("VADER is smart, handsome, and funny.", 'POSITIF'),
        ("VADER is VERY SMART, handsome, and FUNNY!!!", 'POSITIF'),
        ("The book was good.", 'POSITIF'),
        ("The book was bad.", 'NÉGATIF'),
        ("The book was not bad.", 'POSITIF'),  # Double négation
    ]
    
    for text, expected_sentiment in test_cases:
        result = analyzer.analyze(text, "en")
        assert result['sentiment'] == expected_sentiment, f"Failed for: {text}"