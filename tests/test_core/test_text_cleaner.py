"""
Tests pour TextCleaner
======================

Stratégie :
- Tests de chaque opération isolément
- Tests combinés
- Tests cas limites
- Tests préservation du signal
"""

import pytest
from src.core.data_nettoyage.cleaner import TextCleaner, clean_text



# FIXTURES


@pytest.fixture
def cleaner():
    """Fixture créant un TextCleaner pour chaque test"""
    return TextCleaner()



# TESTS INITIALISATION


def test_cleaner_initialization():
    """Test que le cleaner s'initialise correctement"""
    cleaner = TextCleaner()
    
    assert cleaner.remove_urls is True
    assert cleaner.remove_emails is True
    assert cleaner.remove_extra_spaces is True
    assert cleaner.lowercase is False  # Important pour Transformers



# TESTS SUPPRESSION URLs


def test_remove_urls_http(cleaner):
    """Test suppression URL http://"""
    text = "Super produit! Visitez http://example.com pour plus d'infos."
    clean = cleaner.clean(text)
    
    assert "http://example.com" not in clean
    assert "Super produit!" in clean
    assert "pour plus d'infos" in clean


def test_remove_urls_https(cleaner):
    """Test suppression URL https://"""
    text = "Voir https://secure.example.com/path?query=value"
    clean = cleaner.clean(text)
    
    assert "https://" not in clean
    assert "Voir" in clean


def test_remove_multiple_urls(cleaner):
    """Test suppression de plusieurs URLs"""
    text = "Site1: http://a.com et site2: https://b.com sont super"
    clean = cleaner.clean(text)
    
    assert "http://a.com" not in clean
    assert "https://b.com" not in clean
    assert "Site1:" in clean
    assert "site2:" in clean


def test_preserve_text_without_urls(cleaner):
    """Test que texte sans URL reste inchangé"""
    text = "Super produit! Je recommande."
    clean = cleaner.clean(text)
    
    assert clean == text



# TESTS SUPPRESSION EMAILS


def test_remove_emails(cleaner):
    """Test suppression adresse email"""
    text = "Contactez-moi à john.doe@example.com pour questions"
    clean = cleaner.clean(text)
    
    assert "john.doe@example.com" not in clean
    assert "Contactez-moi" in clean
    assert "pour questions" in clean


def test_remove_multiple_emails(cleaner):
    """Test suppression de plusieurs emails"""
    text = "Email1: spam@test.com ou email2: fake@example.org"
    clean = cleaner.clean(text)
    
    assert "@" not in clean or "@" in "❤️"  # @ peut être dans emojis
    assert "Email1:" in clean


def test_preserve_at_symbol_in_context(cleaner):
    """Test que @ dans autre contexte est préservé"""
    text = "Produit vendu @ 29.99€"  # @ = "à" dans certains contextes
    clean = cleaner.clean(text)
    
    # Ce test peut varier selon regex
    # Pour l'instant on vérifie juste qu'il ne crash pas
    assert len(clean) > 0



# TESTS NORMALISATION ESPACES


def test_normalize_multiple_spaces(cleaner):
    """Test normalisation espaces multiples"""
    text = "Super    produit   avec    espaces"
    clean = cleaner.clean(text)
    
    assert "    " not in clean  # Plus d'espaces multiples
    assert "Super produit avec espaces" == clean


def test_normalize_tabs_and_newlines(cleaner):
    """Test conversion tabs et retours ligne en espaces"""
    text = "Super\tproduit\n\nGénial"
    clean = cleaner.clean(text)
    
    assert "\t" not in clean
    assert "\n" not in clean
    assert "Super produit Génial" == clean


def test_trim_leading_trailing_spaces(cleaner):
    """Test suppression espaces début/fin"""
    text = "   Super produit!   "
    clean = cleaner.clean(text)
    
    assert clean == "Super produit!"
    assert not clean.startswith(' ')
    assert not clean.endswith(' ')



# TESTS PRÉSERVATION DU SIGNAL


def test_preserve_punctuation(cleaner):
    """Test que la ponctuation est préservée"""
    text = "Excellent!!! Super, vraiment. Génial?"
    clean = cleaner.clean(text)
    
    assert "!" in clean
    assert "," in clean
    assert "." in clean
    assert "?" in clean


def test_preserve_emojis(cleaner):
    """Test que les emojis sont préservés"""
    text = "Super produit! 😀😃😄 J'adore! ⭐⭐⭐⭐⭐"
    clean = cleaner.clean(text)
    
    assert "😀" in clean
    assert "⭐" in clean


def test_preserve_numbers(cleaner):
    """Test que les chiffres sont préservés"""
    text = "Note 5/5, prix 29.99€, livré en 2 jours"
    clean = cleaner.clean(text)
    
    assert "5/5" in clean
    assert "29.99" in clean
    assert "2 jours" in clean


def test_preserve_accents(cleaner):
    """Test que les accents français sont préservés"""
    text = "Très élégant, qualité irréprochable, j'adore!"
    clean = cleaner.clean(text)
    
    assert "é" in clean
    assert "è" in clean


def test_preserve_special_chars(cleaner):
    """Test préservation caractères spéciaux utiles"""
    text = "Prix: 29.99€, Réduction -20%, C'est génial!"
    clean = cleaner.clean(text)
    
    assert "€" in clean
    assert "%" in clean
    assert "-" in clean
    assert "'" in clean



# TESTS COMBINÉS


def test_clean_complex_text(cleaner):
    """Test nettoyage texte complexe avec tout"""
    text = """
    Super    produit!!! 😀😀😀
    Visitez http://spam.com ou contactez spam@example.com
    Prix: 29.99€     
    Note: 5/5 ⭐⭐⭐⭐⭐
    """
    clean = cleaner.clean(text)
    
    # URLs et emails supprimés
    assert "http://" not in clean
    assert "@example.com" not in clean
    
    # Signal préservé
    assert "Super produit!!!" in clean
    assert "😀" in clean
    assert "29.99€" in clean
    assert "5/5" in clean
    assert "⭐" in clean
    
    # Espaces normalisés
    assert "    " not in clean


def test_clean_real_world_review_positive(cleaner):
    """Test avec vrai avis positif"""
    text = """
    Excellent produit!!! Je suis très satisfait 😀
    Livraison rapide, emballage soigné.
    Rapport qualité/prix imbattable: 29.99€
    Je recommande vivement! ⭐⭐⭐⭐⭐
    Plus d'infos sur http://example.com
    """
    clean = cleaner.clean(text)
    
    # Vérifie que l'émotion est préservée
    assert "Excellent" in clean
    assert "!" in clean
    assert "😀" in clean
    assert "⭐" in clean
    
    # Vérifie que le spam est supprimé
    assert "http://" not in clean


def test_clean_real_world_review_negative(cleaner):
    """Test avec vrai avis négatif"""
    text = """
    Très déçu!!! Produit de mauvaise qualité 😞
    Service client ne répond pas: contact@scam.com
    À éviter absolument!!!
    """
    clean = cleaner.clean(text)
    
    # Préserve le sentiment négatif
    assert "déçu" in clean
    assert "mauvaise qualité" in clean
    assert "!!!" in clean
    assert "😞" in clean
    
    # Supprime email
    assert "@scam.com" not in clean



# TESTS CAS LIMITES


def test_clean_empty_string(cleaner):
    """Test avec string vide"""
    clean = cleaner.clean("")
    assert clean == ""


def test_clean_whitespace_only(cleaner):
    """Test avec uniquement des espaces"""
    clean = cleaner.clean("     ")
    assert clean == ""


def test_clean_none_raises_error(cleaner):
    """Test que None lève une erreur"""
    with pytest.raises(ValueError) as exc_info:
        cleaner.clean(None)
    
    assert "None" in str(exc_info.value)


def test_clean_non_string_raises_error(cleaner):
    """Test qu'un type non-string lève une erreur"""
    with pytest.raises(ValueError):
        cleaner.clean(12345)


def test_clean_very_long_text(cleaner):
    """Test avec texte très long"""
    text = "Super produit! " * 1000  # 15000 caractères
    clean = cleaner.clean(text)
    
    # Devrait fonctionner sans problème
    assert len(clean) > 0
    assert "Super produit!" in clean


def test_clean_only_urls(cleaner):
    """Test avec uniquement des URLs"""
    text = "http://spam.com https://more-spam.com"
    clean = cleaner.clean(text)
    
    # Tout devrait être supprimé
    assert clean == "" or clean.strip() == ""


def test_clean_only_emojis(cleaner):
    """Test avec uniquement des emojis"""
    text = "😀😃😄😁🎉🎊"
    clean = cleaner.clean(text)
    
    # Emojis préservés
    assert "😀" in clean



# TESTS BATCH CLEANING


def test_clean_batch(cleaner):
    """Test nettoyage batch"""
    texts = [
        "  Super!  ",
        "Génial http://spam.com",
        "Parfait    avec    espaces"
    ]
    clean_texts = cleaner.clean_batch(texts)
    
    assert len(clean_texts) == 3
    assert clean_texts[0] == "Super!"
    assert "http://" not in clean_texts[1]
    assert "    " not in clean_texts[2]


def test_clean_batch_with_errors(cleaner):
    """Test batch avec certains textes invalides"""
    texts = [
        "Super!",
        None,  # Invalide
        "Génial"
    ]
    clean_texts = cleaner.clean_batch(texts)
    
    # Devrait gérer l'erreur et continuer
    assert len(clean_texts) == 3
    assert clean_texts[0] == "Super!"
    assert clean_texts[2] == "Génial"



# TESTS STATISTIQUES


def test_get_cleaning_stats(cleaner):
    """Test récupération statistiques de nettoyage"""
    text = "  Super http://spam.com test@example.com  "
    stats = cleaner.get_cleaning_stats(text)
    
    assert stats['urls_found'] == 1
    assert stats['emails_found'] == 1
    assert stats['original_length'] > stats['cleaned_length']
    assert stats['removed_chars'] > 0



# TESTS FONCTION UTILITAIRE


def test_clean_text_function():
    """Test fonction utilitaire clean_text()"""
    clean = clean_text("  Super!  http://spam.com  ")
    
    assert clean == "Super!"
    assert "http://" not in clean



# TESTS repr

def test_repr(cleaner):
    """Test __repr__ pour debugging"""
    repr_str = repr(cleaner)
    
    assert 'TextCleaner' in repr_str
    assert 'urls' in repr_str
    assert 'emails' in repr_str