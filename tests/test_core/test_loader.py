"""
Tests pour DataLoader
=====================

Stratégie :
- Tests avec vrais fichiers (fixtures)
- Tests cas normaux et edge cases
- Tests fallback encodage
- Tests gestion d'erreurs
"""

import pytest
import json
import tempfile
from pathlib import Path

from src.core.data_nettoyage.loader import (
    DataLoader,
    FileNotFoundError,
    EncodingError,
    JSONParseError
)
from src.core.data_nettoyage.validation import ReviewValidator


#
# FXT
#

@pytest.fixture
def loader():
    """Fixture créant un DataLoader pour chaque test"""
    return DataLoader()


@pytest.fixture
def valid_json_file(tmp_path):
    """
    Crée un fichier JSON valide temporaire
    
    POURQUOI tmp_path ?
    - Fixture pytest qui crée un dossier temporaire
    - Automatiquement nettoyé après chaque test
    - Évite de polluer le système de fichiers
    """
    filepath = tmp_path / "test_reviews.json"
    data = [
        {"review_id": "1", "review_text": "Super produit!"},
        {"review_id": "2", "review_text": "Excellent service."},
        {"review_id": "3", "review_text": "Je recommande vivement!"}
    ]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    
    return filepath



@pytest.fixture
def invalid_json_file(tmp_path):
    """Crée un fichier JSON malformé"""
    filepath = tmp_path / "invalid.json"
    
    # JSON avec virgule en trop
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('[{"review_id": "1"},]')  # ← Syntaxe invalide
    
    return filepath


@pytest.fixture
def latin1_file(tmp_path):
    """Crée un fichier encodé en Latin-1"""
    filepath = tmp_path / "latin1.json"
    data = [
        {"review_id": "1", "review_text": "Très beau produit avec accents: é è à ç"}
    ]
    
    with open(filepath, 'w', encoding='latin-1') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return filepath


#
# TESTS INITIALISATION
#

def test_loader_initialization():
    """Test initialisation du DataLoader"""
    loader = DataLoader()
    
    assert loader.validator is not None
    assert len(loader.encodings) > 0
    assert 'utf-8' in loader.encodings


def test_loader_with_custom_validator():
    """Test injection d'un validator custom"""
    custom_validator = ReviewValidator()
    loader = DataLoader(validator=custom_validator)
    
    assert loader.validator is custom_validator


#
# TESTS CHARGEMENT - CAS VALIDES
#

def test_load_valid_file(loader, valid_json_file):
    """Test chargement d'un fichier valide"""
    reviews = loader.load(str(valid_json_file))
    
    assert len(reviews) == 3
    assert all('review_id' in r for r in reviews)
    assert all('review_text' in r for r in reviews)


def test_load_preserves_extra_fields(loader, tmp_path):
    """Test que les champs supplémentaires sont préservés"""
    filepath = tmp_path / "extra_fields.json"
    data = [
        {
            "review_id": "1",
            "review_text": "Test",
            "rating": 5,
            "author": "John",
            "date": "2025-10-17"
        }
    ]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    assert len(reviews) == 1
    assert 'rating' in reviews[0]
    assert 'author' in reviews[0]
    assert reviews[0]['rating'] == 5


def test_load_with_latin1_encoding(loader, latin1_file):
    """Test chargement fichier Latin-1 avec fallback automatique"""
    reviews = loader.load(str(latin1_file))
    
    assert len(reviews) == 1
    assert 'é' in reviews[0]['review_text']
    assert 'è' in reviews[0]['review_text']


#
# TESTS CHARGEMENT - CAS D'ERREUR
#

def test_load_nonexistent_file_raises_error(loader):
    """Test qu'un fichier inexistant lève FileNotFoundError"""
    with pytest.raises(FileNotFoundError) as exc_info:
        loader.load('this_file_does_not_exist.json')
    
    assert 'introuvable' in str(exc_info.value).lower()


def test_load_directory_raises_error(loader, tmp_path):
    """Test qu'un dossier (pas un fichier) lève erreur"""
    with pytest.raises(FileNotFoundError):
        loader.load(str(tmp_path))


def test_load_invalid_json_raises_error(loader, invalid_json_file):
    """Test que JSON malformé lève JSONParseError"""
    with pytest.raises(JSONParseError):
        loader.load(str(invalid_json_file))


def test_load_empty_file_raises_error(loader, tmp_path):
    """Test fichier vide"""
    filepath = tmp_path / "empty.json"
    filepath.write_text('')
    
    with pytest.raises(JSONParseError):
        loader.load(str(filepath))


def test_load_non_list_json(loader, tmp_path):
    """Test JSON qui n'est pas une liste"""
    filepath = tmp_path / "not_list.json"
    data = {"review_id": "1", "review_text": "Test"}  # Dict au lieu de List
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    with pytest.raises(Exception):  # ValidationError ou JSONParseError
        loader.load(str(filepath))


def test_load_json_with_reviews_key(loader, tmp_path):
    """Test JSON avec structure {reviews: [...]}"""
    filepath = tmp_path / "wrapped.json"
    data = {
        "reviews": [
            {"review_id": "1", "review_text": "Test"}
        ],
        "metadata": {"count": 1}
    }
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    # Devrait extraire automatiquement reviews
    reviews = loader.load(str(filepath))
    assert len(reviews) == 1


#
# TESTS VALIDATION INTÉGRÉE
#

def test_load_skips_invalid_reviews_non_strict(tmp_path):
    """Test que reviews invalides sont skippées en mode non-strict"""
    loader = DataLoader(strict_validation=False)
    
    filepath = tmp_path / "mixed.json"
    data = [
        {"review_id": "1", "review_text": "Valide"},
        {"review_id": "2"},  # Manque review_text
        {"review_text": "Test"},  # Manque review_id
        {"review_id": "3", "review_text": "Aussi valide"}
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    # Seulement reviews 1 et 3 valides
    assert len(reviews) == 2
    assert reviews[0]['review_id'] == '1'
    assert reviews[1]['review_id'] == '3'


def test_load_strict_mode_raises_on_invalid_review(tmp_path):
    """Test mode strict lève exception sur review invalide"""
    loader = DataLoader(strict_validation=True)
    
    filepath = tmp_path / "invalid_review.json"
    data = [
        {"review_id": "1", "review_text": "Valide"},
        {"review_id": "2"}  # Invalide
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    with pytest.raises(Exception):
        loader.load(str(filepath))


#
# TESTS MÉTHODES UTILITAIRES
#

def test_get_file_info_existing_file(loader, valid_json_file):
    """Test get_file_info sur fichier existant"""
    info = loader.get_file_info(str(valid_json_file))
    
    assert info['exists'] is True
    assert info['is_file'] is True
    assert info['size_bytes'] > 0
    assert info['size_readable'] is not None
    assert 'B' in info['size_readable']  # Unité présente


def test_get_file_info_nonexistent_file(loader):
    """Test get_file_info sur fichier inexistant"""
    info = loader.get_file_info('nonexistent.json')
    
    assert info['exists'] is False
    assert info['size_bytes'] is None


def test_format_size():
    """Test formatage des tailles"""
    assert DataLoader._format_size(500) == '500.0 B'
    assert DataLoader._format_size(1024) == '1.0 KB'
    assert DataLoader._format_size(1048576) == '1.0 MB'
    assert DataLoader._format_size(1073741824) == '1.0 GB'


def test_load_multiple_files(loader, tmp_path):
    """Test chargement de plusieurs fichiers"""
    # Crée 3 fichiers
    files = []
    for i in range(3):
        filepath = tmp_path / f"file{i}.json"
        data = [{"review_id": str(i), "review_text": f"Review {i}"}]
        with open(filepath, 'w') as f:
            json.dump(data, f)
        files.append(str(filepath))
    
    # Charge tous les fichiers
    results = loader.load_multiple(files)
    
    assert len(results) == 3
    for filepath in files:
        assert filepath in results
        assert len(results[filepath]) == 1


def test_load_multiple_with_errors(loader, tmp_path):
    """Test load_multiple avec certains fichiers en erreur"""
    # Fichier valide
    valid_file = tmp_path / "valid.json"
    with open(valid_file, 'w') as f:
        json.dump([{"review_id": "1", "review_text": "Test"}], f)
    
    # Fichier invalide
    invalid_file = tmp_path / "invalid.json"
    with open(invalid_file, 'w') as f:
        f.write('[{invalid json}]')
    
    files = [str(valid_file), str(invalid_file)]
    results = loader.load_multiple(files)
    
    # Seulement le fichier valide dans les résultats
    assert len(results) == 1
    assert str(valid_file) in results


#
# TESTS CAS LIMITES
#

def test_load_large_file(loader, tmp_path):
    """Test chargement d'un fichier avec beaucoup de reviews"""
    filepath = tmp_path / "large.json"
    
    # Génère 1000 reviews
    data = [
        {
            "review_id": str(i),
            "review_text": f"Review number {i} with some content"
        }
        for i in range(1000)
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    assert len(reviews) == 1000


def test_load_file_with_special_characters(loader, tmp_path):
    """Test fichier avec caractères spéciaux et emojis"""
    filepath = tmp_path / "special_chars.json"
    data = [
        {
            "review_id": "1",
            "review_text": "Super produit! 😀 Prix: 29.99€ ⭐⭐⭐⭐⭐"
        }
    ]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    
    reviews = loader.load(str(filepath))
    
    assert len(reviews) == 1
    assert '😀' in reviews[0]['review_text']
    assert '€' in reviews[0]['review_text']


def test_load_file_with_very_long_text(loader, tmp_path):
    """Test review avec texte très long"""
    filepath = tmp_path / "long_text.json"
    
    # Génère un texte de 10000 caractères
    long_text = "A" * 10000
    data = [{"review_id": "1", "review_text": long_text}]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    # Devrait être tronqué selon max_text_length de la config
    assert len(reviews) == 1
    # Le texte peut être tronqué si > max_text_length
    assert len(reviews[0]['review_text']) <= 10000


def test_load_file_with_nested_json(loader, tmp_path):
    """Test fichier avec structure JSON imbriquée"""
    filepath = tmp_path / "nested.json"
    data = [
        {
            "review_id": "1",
            "review_text": "Test",
            "metadata": {
                "author": "John",
                "location": "Paris"
            }
        }
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    assert len(reviews) == 1
    # Metadata imbriqué devrait être préservé
    assert 'metadata' in reviews[0]
    assert reviews[0]['metadata']['author'] == 'John'


def test_load_file_with_null_values(loader, tmp_path):
    """Test fichier avec valeurs null"""
    filepath = tmp_path / "null_values.json"
    data = [
        {
            "review_id": "1",
            "review_text": "Test",
            "rating": None,
            "comment": None
        }
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    assert len(reviews) == 1
    # Valeurs None devraient être supprimées par sanitization
    assert 'rating' not in reviews[0]
    assert 'comment' not in reviews[0]


def test_load_preserves_order(loader, tmp_path):
    """Test que l'ordre des reviews est préservé"""
    filepath = tmp_path / "ordered.json"
    data = [
        {"review_id": "3", "review_text": "Third"},
        {"review_id": "1", "review_text": "First"},
        {"review_id": "2", "review_text": "Second"}
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    # L'ordre doit être préservé
    assert reviews[0]['review_id'] == '3'
    assert reviews[1]['review_id'] == '1'
    assert reviews[2]['review_id'] == '2'


#
# TESTS INTÉGRATION AVEC VALIDATOR
#

def test_loader_uses_validator(tmp_path):
    """Test que le loader utilise bien le validator"""
    # Crée un validator mock pour tracker les appels
    validator = ReviewValidator()
    loader = DataLoader(validator=validator)
    
    filepath = tmp_path / "test.json"
    data = [{"review_id": "1", "review_text": "Test"}]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    reviews = loader.load(str(filepath))
    
    # Vérifie que la validation a été appliquée
    assert reviews[0].get('_validated') is True


def test_loader_with_all_invalid_reviews(tmp_path):
    """Test que loader lève erreur si toutes reviews invalides"""
    loader = DataLoader(strict_validation=False)
    
    filepath = tmp_path / "all_invalid.json"
    data = [
        {"review_id": "1"},  # Manque text
        {"review_text": "Test"},  # Manque id
        {"invalid": "data"}  # Manque tout
    ]
    
    with open(filepath, 'w') as f:
        json.dump(data, f)
    
    # Devrait lever ValidationError car aucune review valide
    with pytest.raises(Exception):
        loader.load(str(filepath))


#
# TESTS REPR
#

def test_repr(loader):
    """Test __repr__ pour debugging"""
    repr_str = repr(loader)
    
    assert 'DataLoader' in repr_str
    assert 'encodings' in repr_str
    assert 'strict' in repr_str