"""
Tests pour l'interface SentimentAnalyzer
========================================

On teste les méthodes concrètes et crée un mock pour tester l'interface
"""

import pytest
from src.core.analyseur_sentiment.analyzer import SentimentAnalyzer, AnalysisError



# MOCK ANALYZER (Pour tester l'interface)


class MockAnalyzer(SentimentAnalyzer):
    """Analyseur mock pour tester l'interface"""
    
    def analyze(self, text: str, language: str = 'fr') -> dict:
        """Implémentation simple qui retourne un score fixe"""
        return {
            'score': 0.5,
            'sentiment': 'POSITIF',
            'confidence': 0.9,
            'analyzer': self.get_name(),
            'language': language
        }
    
    def get_name(self) -> str:
        return "MockAnalyzer"



# FIXTURES


@pytest.fixture
def analyzer():
    """Fixture créant un MockAnalyzer"""
    return MockAnalyzer()



# TESTS CLASSIFICATION


def test_classify_positive(analyzer):
    """Test classification score positif"""
    assert analyzer.classify(0.8) == 'POSITIF'
    assert analyzer.classify(0.1) == 'POSITIF'
    assert analyzer.classify(0.05) == 'POSITIF'  # Seuil par défaut


def test_classify_negative(analyzer):
    """Test classification score négatif"""
    assert analyzer.classify(-0.8) == 'NÉGATIF'
    assert analyzer.classify(-0.1) == 'NÉGATIF'
    assert analyzer.classify(-0.05) == 'NÉGATIF'  # Seuil par défaut


def test_classify_neutral(analyzer):
    """Test classification score neutre"""
    assert analyzer.classify(0.0) == 'NEUTRE'
    assert analyzer.classify(0.04) == 'NEUTRE'  # Juste en dessous du seuil positif
    assert analyzer.classify(-0.04) == 'NEUTRE'  # Juste au-dessus du seuil négatif


def test_classify_with_custom_thresholds():
    """Test classification avec seuils personnalisés"""
    config = {
        'positive_threshold': 0.2,  # Plus strict
        'negative_threshold': -0.2
    }
    analyzer = MockAnalyzer(config)
    
    # 0.1 est neutre avec seuil 0.2
    assert analyzer.classify(0.1) == 'NEUTRE'
    
    # 0.3 est positif
    assert analyzer.classify(0.3) == 'POSITIF'



# TESTS VALIDATION


def test_validate_input_valid_text(analyzer):
    """Test validation avec texte valide"""
    # Ne devrait pas lever d'exception
    analyzer.validate_input("Super produit", "fr")


def test_validate_input_none_raises_error(analyzer):
    """Test que None lève ValueError"""
    with pytest.raises(ValueError) as exc_info:
        analyzer.validate_input(None, "fr")
    
    assert "chaîne non vide" in str(exc_info.value)


def test_validate_input_empty_string_raises_error(analyzer):
    """Test que string vide lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.validate_input("", "fr")


def test_validate_input_whitespace_only_raises_error(analyzer):
    """Test que espaces seuls lèvent ValueError"""
    with pytest.raises(ValueError) as exc_info:
        analyzer.validate_input("   ", "fr")
    
    assert "vide après nettoyage" in str(exc_info.value)


def test_validate_input_non_string_raises_error(analyzer):
    """Test que type non-string lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.validate_input(12345, "fr")


def test_validate_input_unsupported_language_warns(analyzer, caplog):
    """Test que langue non supportée génère un warning"""
    analyzer.validate_input("Test", "de")  # Allemand non supporté
    
    # Vérifie qu'un warning a été loggé
    assert "non supportée" in caplog.text



# TESTS INTERFACE


def test_analyzer_initialization():
    """Test initialisation avec et sans config"""
    # Sans config
    analyzer1 = MockAnalyzer()
    assert analyzer1.config == {}
    
    # Avec config
    config = {'threshold': 0.1}
    analyzer2 = MockAnalyzer(config)
    assert analyzer2.config == config


def test_analyzer_get_name(analyzer):
    """Test méthode get_name()"""
    assert analyzer.get_name() == "MockAnalyzer"


def test_analyzer_analyze_returns_correct_structure(analyzer):
    """Test que analyze() retourne la bonne structure"""
    result = analyzer.analyze("Test", "fr")
    
    # Vérifie que toutes les clés obligatoires sont présentes
    assert 'score' in result
    assert 'sentiment' in result
    assert 'confidence' in result
    assert 'analyzer' in result
    assert 'language' in result


def test_analyzer_repr(analyzer):
    """Test __repr__"""
    repr_str = repr(analyzer)
    assert 'MockAnalyzer' in repr_str



# TESTS ABSTRACT METHODS


def test_cannot_instantiate_abstract_class():
    """Test qu'on ne peut pas instancier SentimentAnalyzer directement"""
    with pytest.raises(TypeError):
        # Devrait lever TypeError car méthodes abstraites non implémentées
        SentimentAnalyzer()


def test_must_implement_abstract_methods():
    """Test qu'une classe concrète doit implémenter les méthodes abstraites"""
    
    # Classe qui n'implémente pas analyze()
    class IncompleteAnalyzer(SentimentAnalyzer):
        def get_name(self):
            return "Incomplete"
        # Manque analyze()
    
    # Ne peut pas être instanciée
    with pytest.raises(TypeError):
        IncompleteAnalyzer()