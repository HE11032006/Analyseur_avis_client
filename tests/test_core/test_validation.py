"""
Tests pour ReviewValidator
===========================

Stratégie :
- Tests unitaires pour chaque méthode
- Tests cas normaux et edge cases
- Tests de sanitization
"""

import pytest
from src.core.data_nettoyage.validation import (
    ReviewValidator,
    ValidationError,
    InvalidDataError,
    MissingFieldError
)


#
# FIXTURES
#

@pytest.fixture
def validator():
    """Fixture créant un validator pour chaque test"""
    return ReviewValidator()


@pytest.fixture
def valid_review():
    """Fixture d'une review valide standard"""
    return {
        'review_id': '123',
        'review_text': 'Excellent produit, je recommande vivement!'
    }


@pytest.fixture
def minimal_review():
    """Review valide minimale (juste les champs requis)"""
    return {
        'review_id': '1',
        'review_text': 'OK.'
    }


#
# TESTS INITIALISATION
#

def test_validator_initialization(validator):
    """Test que le validator s'initialise avec la config"""
    assert 'review_id' in validator.required_fields
    assert 'review_text' in validator.required_fields
    assert validator.min_text_length > 0
    assert validator.max_text_length > 0


#
# TESTS VALIDATION INDIVIDUELLE - CAS VALIDES
#

def test_validate_valid_review(validator, valid_review):
    """Test validation d'une review valide"""
    is_valid, clean_review, error = validator.validate(valid_review)
    
    assert is_valid is True
    assert clean_review is not None
    assert error is None
    assert clean_review['review_id'] == '123'
    assert '_validated' in clean_review  # Metadata ajoutée


def test_validate_minimal_review(validator, minimal_review):
    """Test avec review minimale valide"""
    is_valid, clean_review, error = validator.validate(minimal_review)
    
    assert is_valid is True
    assert clean_review['review_text'] == 'OK.'


def test_validate_review_with_extra_fields(validator):
    """Test review avec champs supplémentaires (acceptés)"""
    review = {
        'review_id': '1',
        'review_text': 'Super!',
        'rating': 5,
        'author': 'John Doe',
        'date': '2025-10-17'
    }
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is True
    # Champs extra préservés
    assert 'rating' in clean_review
    assert 'author' in clean_review


# TESTS VALIDATION - CAS INVALIDES


def test_validate_missing_review_id(validator):
    """Test review sans review_id"""
    review = {'review_text': 'Super produit!'}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False
    assert clean_review is None
    assert 'review_id' in error


def test_validate_missing_review_text(validator):
    """Test review sans review_text"""
    review = {'review_id': '123'}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False
    assert 'review_text' in error


def test_validate_empty_review_text(validator):
    """Test review_text vide"""
    review = {'review_id': '1', 'review_text': ''}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False
    assert 'vide' in error.lower()


def test_validate_whitespace_only_text(validator):
    """Test review_text avec uniquement des espaces"""
    review = {'review_id': '1', 'review_text': '     '}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False


def test_validate_none_review_text(validator):
    """Test review_text = None"""
    review = {'review_id': '1', 'review_text': None}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False


def test_validate_non_string_review_text(validator):
    """Test review_text qui n'est pas une string"""
    review = {'review_id': '1', 'review_text': 12345}
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is False


def test_validate_too_short_text(validator):
    """Test texte trop court (< min_length)"""
    # Suppose min_length = 3
    review = {'review_id': '1', 'review_text': 'OK'}  # 2 caractères
    is_valid, clean_review, error = validator.validate(review)
    
    # Devrait être invalide si min_length > 2
    if validator.min_text_length > 2:
        assert is_valid is False
        assert 'court' in error.lower()


def test_validate_non_dict_review(validator):
    """Test avec review qui n'est pas un dict"""
    is_valid, clean_review, error = validator.validate("not a dict")
    
    assert is_valid is False
    assert 'dict' in error.lower()



# TESTS SANITIZATION


def test_sanitize_trims_whitespace(validator):
    """Test que les espaces en début/fin sont supprimés"""
    review = {
        'review_id': '1',
        'review_text': '   Super produit!   '
    }
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is True
    assert clean_review['review_text'] == 'Super produit!'
    assert not clean_review['review_text'].startswith(' ')


def test_sanitize_converts_review_id_to_string(validator):
    """Test que review_id est converti en string"""
    review = {
        'review_id': 123,  # int
        'review_text': 'Test'
    }
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is True
    assert isinstance(clean_review['review_id'], str)
    assert clean_review['review_id'] == '123'


def test_sanitize_removes_none_values(validator):
    """Test que les valeurs None sont supprimées"""
    review = {
        'review_id': '1',
        'review_text': 'Test',
        'extra_field': None
    }
    is_valid, clean_review, error = validator.validate(review)
    
    assert is_valid is True
    assert 'extra_field' not in clean_review


def test_sanitize_adds_metadata(validator, valid_review):
    """Test que des metadata sont ajoutées"""
    is_valid, clean_review, error = validator.validate(valid_review)
    
    assert is_valid is True
    assert '_validated' in clean_review
    assert clean_review['_validated'] is True
    assert '_text_length' in clean_review
    assert clean_review['_text_length'] > 0


# TESTS VALIDATION BATCH


def test_validate_batch_all_valid(validator):
    """Test batch avec toutes reviews valides"""
    reviews = [
        {'review_id': '1', 'review_text': 'Super!'},
        {'review_id': '2', 'review_text': 'Excellent!'},
        {'review_id': '3', 'review_text': 'Parfait!'}
    ]
    valid_reviews = validator.validate_batch(reviews, strict=False)
    
    assert len(valid_reviews) == 3


def test_validate_batch_some_invalid_non_strict(validator):
    """Test batch avec reviews invalides en mode non-strict"""
    reviews = [
        {'review_id': '1', 'review_text': 'Super!'},
        {'review_id': '2'},  # Manque review_text
        {'review_text': 'Test'},  # Manque review_id
        {'review_id': '3', 'review_text': 'OK!'}
    ]
    valid_reviews = validator.validate_batch(reviews, strict=False)
    
    # Seulement reviews 1 et 3 valides
    assert len(valid_reviews) == 2
    assert valid_reviews[0]['review_id'] == '1'
    assert valid_reviews[1]['review_id'] == '3'


def test_validate_batch_invalid_strict_raises_error(validator):
    """Test batch avec review invalide en mode strict"""
    reviews = [
        {'review_id': '1', 'review_text': 'Super!'},
        {'review_id': '2'},  # Invalide
    ]
    
    with pytest.raises(InvalidDataError):
        validator.validate_batch(reviews, strict=True)


def test_validate_batch_empty_list(validator):
    """Test batch avec liste vide"""
    valid_reviews = validator.validate_batch([], strict=False)
    assert len(valid_reviews) == 0


def test_validate_batch_not_a_list_raises_error(validator):
    """Test que validate_batch lève erreur si pas une liste"""
    with pytest.raises(ValidationError):
        validator.validate_batch("not a list")


def test_validate_batch_all_invalid_raises_error(validator):
    """Test batch avec que des reviews invalides"""
    reviews = [
        {'review_id': '1'},  # Manque text
        {'review_text': 'Test'},  # Manque id
    ]
    
    with pytest.raises(ValidationError) as exc_info:
        validator.validate_batch(reviews, strict=False)
    
    assert 'Aucune review valide' in str(exc_info.value)


#
# TESTS MÉTHODES HELPER
#

def test_has_required_fields_true(validator, valid_review):
    """Test has_required_fields avec review valide"""
    assert validator.has_required_fields(valid_review) is True


def test_has_required_fields_false(validator):
    """Test has_required_fields avec review invalide"""
    review = {'review_id': '1'}  # Manque review_text
    assert validator.has_required_fields(review) is False


def test_repr(validator):
    """Test __repr__ pour debugging"""
    repr_str = repr(validator)
    assert 'ReviewValidator' in repr_str
    assert 'required' in repr_str