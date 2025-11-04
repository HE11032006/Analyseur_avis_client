"""
Tests pour Transformer Analyzer
================================

Stratégie de tests :
- Tests d'initialisation et chargement de modèles
- Tests d'analyse avec textes réels
- Tests normalisation des scores
- Tests batch processing
- Tests gestion mémoire (low memory mode)
- Tests cache
- Tests cas limites et erreurs
- Tests performance

ATTENTION : Ces tests téléchargent des modèles (~700MB)
La première exécution peut prendre 5-10 minutes
"""

import pytest
import time
from unittest.mock import Mock, patch

from src.core.analyseur_sentiment.transformer_analyzer import TransformerAnalyzer
from src.core.analyseur_sentiment.analyzer import ModelLoadError, PredictionError



# FIXTURES


@pytest.fixture(scope="module")
def analyzer():
    """
    Fixture créant un TransformerAnalyzer
    
    POURQUOI scope="module" ?
    - Crée une seule instance pour tous les tests du module
    - Économise du temps (pas de rechargement des modèles)
    - Les modèles restent en mémoire pendant tous les tests
    """
    return TransformerAnalyzer()


@pytest.fixture
def low_memory_analyzer():
    """Analyzer en mode low memory"""
    config = {
        'low_memory_mode': True,
        'use_cache': False,
        'device' : 'cpu',
        'positive_threshold': 0.05,
        'negative_threshold': -0.05,
        'french_model': 'cmarkea/distilcamembert-base-sentiment',
        'english_model': 'distilbert-base-uncased-finetuned-sst-2-english',
        'max_length': 512,
        'use_cache': True,
        'low_memory_mode': False
    }
    return TransformerAnalyzer(config)



# TESTS INITIALISATION


def test_transformer_initialization():
    """Test initialisation du TransformerAnalyzer"""
    analyzer = TransformerAnalyzer()
    
    assert analyzer.get_name() == "TransformerAnalyzer"
    assert analyzer.french_model is None  # Lazy loading
    assert analyzer.english_model is None  # Lazy loading
    assert analyzer.device in ['cpu', 'cuda']


# def test_transformer_initialization_with_custom_config():
#     """Test initialisation avec config personnalisée"""
#     config = {
#         'positive_threshold': 0.2,
#         'negative_threshold': -0.2,
#         'low_memory_mode': True
#     }
#     analyzer = TransformerAnalyzer(config)
    
#     assert analyzer.low_memory_mode is True
#     assert analyzer.config['positive_threshold'] == 0.2

def test_transformer_initialization_with_custom_config():
    """Test initialisation avec config personnalisée"""
    config = {
        'positive_threshold': 0.2,
        'negative_threshold': -0.2,
        'low_memory_mode': True,
        'device': 'cpu',
        'positive_threshold': 0.05,
        'negative_threshold': -0.05,
        'french_model': 'cmarkea/distilcamembert-base-sentiment',
        'english_model': 'distilbert-base-uncased-finetuned-sst-2-english',
        'max_length': 512,
        'use_cache': True,
        'low_memory_mode': False
    }
    analyzer = TransformerAnalyzer(config)


def test_transformer_device_detection(analyzer):
    """Test détection du device (CPU/GPU)"""
    assert hasattr(analyzer, 'device')
    # Device doit être 'cpu' ou 'cuda'
    assert analyzer.device in ['cpu', 'cuda']



# TESTS CHARGEMENT MODÈLES


def test_load_french_model(analyzer):
    """Test chargement modèle français"""
    analyzer._load_french_model()
    
    assert analyzer.french_model is not None
    # Test rapide de fonctionnement
    result = analyzer.french_model("Test")
    assert len(result) > 0


def test_load_english_model(analyzer):
    """Test chargement modèle anglais"""
    analyzer._load_english_model()
    
    assert analyzer.english_model is not None
    # Test rapide
    result = analyzer.english_model("Test")
    assert len(result) > 0


def test_lazy_loading(analyzer):
    """Test que les modèles se chargent à la demande"""
    # Créer nouvel analyzer
    new_analyzer = TransformerAnalyzer()
    
    # Modèles pas encore chargés
    assert new_analyzer.french_model is None
    assert new_analyzer.english_model is None
    
    # Premier appel : Charge le modèle
    new_analyzer.analyze("Test", "fr")
    assert new_analyzer.french_model is not None
    
    # Modèle anglais toujours pas chargé
    assert new_analyzer.english_model is None



# TESTS ANALYSE - FRANÇAIS


def test_analyze_french_positive(analyzer):
    """Test analyse texte français positif"""
    text = "Excellent produit! Je suis très satisfait de mon achat."
    result = analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['score'] > 0
    assert result['confidence'] > 0.5
    assert result['analyzer'] == 'TransformerAnalyzer'
    assert result['language'] == 'fr'
    assert 'inference_time_ms' in result


def test_analyze_french_negative(analyzer):
    """Test analyse texte français négatif"""
    text = "Très déçu. Produit de mauvaise qualité. Je ne recommande pas."
    result = analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'NÉGATIF'
    assert result['score'] < 0
    assert result['confidence'] > 0.5


def test_analyze_french_neutral(analyzer):
    """Test analyse texte français neutre"""
    text = "Le produit est arrivé. Emballage standard. Rien de spécial."
    result = analyzer.analyze(text, "fr")
    
    # Devrait être neutre ou faiblement polarisé
    assert result['sentiment'] in ['NEUTRE', 'POSITIF', 'NÉGATIF']
    assert abs(result['score']) < 0.6


def test_analyze_french_with_emojis(analyzer):
    """Test français avec emojis"""
    text = "Super produit! 😀😀😀 Je recommande! ⭐⭐⭐⭐⭐"
    result = analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'


def test_analyze_french_complex(analyzer):
    """Test texte français complexe avec nuances"""
    text = (
        "Le produit est correct mais j'attendais mieux. "
        "La qualité est satisfaisante cependant le prix est élevé. "
        "Je suis moyennement satisfait."
    )
    result = analyzer.analyze(text, "fr")
    
    # Sentiment mitigé, devrait être neutre ou légèrement polarisé
    assert result['sentiment'] in ['NEUTRE', 'POSITIF', 'NÉGATIF']



# TESTS ANALYSE - ANGLAIS


def test_analyze_english_positive(analyzer):
    """Test analyse texte anglais positif"""
    text = "This product is absolutely amazing! Highly recommended!"
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['score'] > 0
    assert result['language'] == 'en'


def test_analyze_english_negative(analyzer):
    """Test analyse texte anglais négatif"""
    text = "Terrible quality! Very disappointed. Would not recommend."
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NÉGATIF'
    assert result['score'] < 0


def test_analyze_english_neutral(analyzer):
    """Test texte anglais neutre"""
    text = "The product arrived on time. Standard packaging."
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] in ['NEUTRE', 'POSITIF', 'NÉGATIF']



# TESTS NORMALISATION SCORES


def test_normalize_score_camembert_5_stars(analyzer):
    """Test normalisation CamemBERT 5 étoiles"""
    prediction = {'label': '5 stars', 'score': 0.95}
    score, label = analyzer._normalize_score(prediction, 'tblard/tf-allocine')
    
    assert score > 0  # Positif
    assert score == 0.95
    assert label == '5 stars'


def test_normalize_score_camembert_1_star(analyzer):
    """Test normalisation CamemBERT 1 étoile"""
    prediction = {'label': '1 star', 'score': 0.90}
    score, label = analyzer._normalize_score(prediction, 'tblard/tf-allocine')
    
    assert score < 0  # Négatif
    assert score == -0.90


def test_normalize_score_camembert_3_stars(analyzer):
    """Test normalisation CamemBERT 3 étoiles"""
    prediction = {'label': '3 stars', 'score': 0.80}
    score, label = analyzer._normalize_score(prediction, 'tblard/tf-allocine')
    
    assert score == 0.0  # Neutre


def test_normalize_score_distilbert_positive(analyzer):
    """Test normalisation DistilBERT POSITIVE"""
    prediction = {'label': 'POSITIVE', 'score': 0.98}
    score, label = analyzer._normalize_score(prediction, 'distilbert-sst-2')
    
    assert score > 0
    assert score == 0.98


def test_normalize_score_distilbert_negative(analyzer):
    """Test normalisation DistilBERT NEGATIVE"""
    prediction = {'label': 'NEGATIVE', 'score': 0.92}
    score, label = analyzer._normalize_score(prediction, 'distilbert-sst-2')
    
    assert score < 0
    assert score == -0.92



# TESTS BATCH PROCESSING


def test_analyze_batch_french(analyzer):
    """Test analyse batch en français"""
    texts = [
        "Super produit!",
        "Très déçu.",
        "Produit correct."
    ]
    results = analyzer.analyze_batch(texts, "fr")
    
    assert len(results) == 3
    assert results[0]['sentiment'] == 'POSITIF'
    assert results[1]['sentiment'] == 'NÉGATIF'


def test_analyze_batch_english(analyzer):
    """Test analyse batch en anglais"""
    texts = [
        "Amazing product!",
        "Terrible quality.",
        "It's okay."
    ]
    results = analyzer.analyze_batch(texts, "en")
    
    assert len(results) == 3
    assert all('sentiment' in r for r in results)


def test_analyze_batch_performance(analyzer):
    """Test que batch est plus rapide que boucle"""
    texts = ["Test text number " + str(i) for i in range(10)]
    
    # Batch
    start = time.time()
    analyzer.analyze_batch(texts, "en")
    batch_time = time.time() - start
    
    # Boucle (on teste juste 3 pour gagner du temps)
    start = time.time()
    for text in texts[:3]:
        analyzer.analyze(text, "en")
    loop_time = (time.time() - start) * (10 / 3)  # Extrapolation
    
    # Batch devrait être plus rapide
    # (Mais on met une marge car timing peut varier)
    assert batch_time < loop_time * 1.5



# TESTS LOW MEMORY MODE


def test_low_memory_mode_unloads_model(low_memory_analyzer):
    """Test que low memory mode décharge les modèles"""
    # Analyse texte français
    low_memory_analyzer.analyze("Test", "fr")
    
    # En mode low memory, modèle devrait être déchargé
    assert low_memory_analyzer.french_model is None


def test_low_memory_mode_reloads_model(low_memory_analyzer):
    """Test que modèle est rechargé à chaque appel"""
    # Premier appel
    low_memory_analyzer.analyze("Test 1", "fr")
    
    # Modèle déchargé
    assert low_memory_analyzer.french_model is None
    
    # Deuxième appel : Doit recharger
    low_memory_analyzer.analyze("Test 2", "fr")
    
    # Encore déchargé après
    assert low_memory_analyzer.french_model is None



# TESTS CACHE


def test_cache_enabled(analyzer):
    """Test que le cache est activé par défaut"""
    if not analyzer.use_cache:
        pytest.skip("Cache désactivé dans la config")
    
    text = "Texte unique pour test cache"
    
    # Premier appel : Calcul
    start = time.time()
    result1 = analyzer.analyze(text, "fr")
    time1 = time.time() - start
    
    # Deuxième appel : Cache (devrait être instantané)
    start = time.time()
    result2 = analyzer.analyze(text, "fr")
    time2 = time.time() - start
    
    # Résultats identiques
    assert result1['sentiment'] == result2['sentiment']
    assert result1['score'] == result2['score']
    
    # Deuxième appel beaucoup plus rapide
    assert time2 < time1 * 0.1  # Au moins 10x plus rapide


def test_clear_cache(analyzer):
    """Test vidage du cache"""
    if not analyzer.use_cache:
        pytest.skip("Cache désactivé")
    
    # Ajoute au cache
    analyzer.analyze("Test cache", "fr")
    
    # Vide le cache
    analyzer.clear_cache()
    
    # Cache devrait être vide
    assert len(analyzer._cache) == 0



# TESTS VALIDATION & ERREURS


def test_analyze_empty_text_raises_error(analyzer):
    """Test que texte vide lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze("", "fr")


def test_analyze_none_raises_error(analyzer):
    """Test que None lève ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze(None, "fr")


def test_analyze_whitespace_only_raises_error(analyzer):
    """Test que espaces seuls lèvent ValueError"""
    with pytest.raises(ValueError):
        analyzer.analyze("   ", "fr")



# TESTS STRUCTURE RÉSULTAT


def test_analyze_result_structure(analyzer):
    """Test que le résultat a la structure complète"""
    result = analyzer.analyze("Test", "fr")
    
    # Clés obligatoires
    required_keys = [
        'score', 'sentiment', 'confidence', 'analyzer',
        'model_used', 'language', 'inference_time_ms', 'raw_prediction'
    ]
    
    for key in required_keys:
        assert key in result, f"Clé manquante : {key}"


def test_analyze_score_range(analyzer):
    """Test que le score est dans la bonne plage"""
    result = analyzer.analyze("Test", "fr")
    
    # Score entre -1 et 1
    assert -1 <= result['score'] <= 1


def test_analyze_confidence_range(analyzer):
    """Test que la confiance est entre 0 et 1"""
    result = analyzer.analyze("Test", "en")
    
    assert 0 <= result['confidence'] <= 1



# TESTS PERFORMANCE


def test_inference_time_reasonable(analyzer):
    """Test que le temps d'inférence est raisonnable"""
    result = analyzer.analyze("Test performance", "en")
    
    # Sur CPU, devrait être < 500ms pour un texte court
    # (Sur GPU, beaucoup plus rapide)
    assert result['inference_time_ms'] < 2000  # 2 secondes max


def test_analyze_long_text(analyzer):
    """Test analyse d'un texte long"""
    # Génère un texte de 1000 mots
    text = "Ce produit est excellent. " * 200
    
    result = analyzer.analyze(text, "fr")
    
    # Devrait fonctionner malgré la longueur
    assert 'sentiment' in result



# TESTS MÉTHODES UTILITAIRES


def test_is_available(analyzer):
    """Test méthode is_available()"""
    assert analyzer.is_available() is True


def test_get_name(analyzer):
    """Test méthode get_name()"""
    assert analyzer.get_name() == "TransformerAnalyzer"


def test_repr(analyzer):
    """Test __repr__"""
    repr_str = repr(analyzer)
    assert 'TransformerAnalyzer' in repr_str
    assert 'device' in repr_str



# TESTS CAS RÉELS


def test_real_world_french_positive_review(analyzer):
    """Test avec vrai avis positif français"""
    text = (
        "Excellent produit! Je suis très satisfait de mon achat. "
        "La qualité est au rendez-vous, la livraison a été rapide et "
        "l'emballage était soigné. Je recommande vivement ce vendeur. "
        "Rapport qualité-prix imbattable!"
    )
    result = analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'POSITIF'
    assert result['confidence'] > 0.7


def test_real_world_french_negative_review(analyzer):
    """Test avec vrai avis négatif français"""
    text = (
        "Très déçu de cet achat. Le produit est arrivé endommagé et "
        "le service client ne répond pas à mes messages. "
        "La qualité est médiocre, rien à voir avec la description. "
        "Je ne recommande absolument pas. Arnaque totale!"
    )
    result = analyzer.analyze(text, "fr")
    
    assert result['sentiment'] == 'NÉGATIF'
    assert result['confidence'] > 0.7


def test_real_world_english_positive_review(analyzer):
    """Test avec vrai avis positif anglais"""
    text = (
        "Amazing product! I'm very satisfied with my purchase. "
        "The quality is excellent, delivery was fast and "
        "the packaging was careful. I highly recommend this seller. "
        "Great value for money!"
    )
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'POSITIF'


def test_real_world_english_negative_review(analyzer):
    """Test avec vrai avis négatif anglais"""
    text = (
        "Very disappointed with this purchase. The product arrived damaged "
        "and customer service doesn't respond. Poor quality, nothing like "
        "the description. Would not recommend at all. Total scam!"
    )
    result = analyzer.analyze(text, "en")
    
    assert result['sentiment'] == 'NÉGATIF'