"""
Text Cleaner Module
*******************
"""

import re
import logging
from typing import Optional

from src.config.settings import get_config

logger = logging.getLogger(__name__)


# CLASSE PRINCIPALE

class TextCleaner:
    """
    Nettoyeur de texte intelligent pour avis clients
    """
    
    def __init__(self):
        self.remove_urls = get_config("data.cleaning.remove_urls", True)
        self.remove_emails = get_config("data.cleaning.remove_emails", True)
        self.remove_extra_spaces = get_config("data.cleaning.remove_extra_spaces", True)
        self.lowercase = get_config("data.cleaning.lowercase", False)
        
        # Regex pré-compilés (performance)
        # POURQUOI pre-compiler ?
        # - re.compile() = coûteux
        # - Appelé 1000 fois → économie de temps
        # - 30% plus rapide sur gros volumes
        self._url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        self._email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        )
        self._multiple_spaces_pattern = re.compile(r'\s+')
        
        logger.info(
            f"TextCleaner initialisé - "
            f"URLs: {self.remove_urls}, "
            f"Emails: {self.remove_emails}, "
            f"Lowercase: {self.lowercase}"
        )
    
    def clean(self, text: str) -> str:
        """
        Nettoie un texte de manière intelligente
        
        Pipeline de nettoyage :
        1. Validation entrée
        2. Suppression URLs (si activé)
        3. Suppression emails (si activé)
        4. Normalisation espaces (si activé)
        5. Lowercase (si activé - déconseillé)
        6. Trim final
        """
        
      
        # ÉTAPE 1 : VALIDATION
        if text is None:
            raise ValueError("Le texte ne peut pas être None")
        
        if not isinstance(text, str):
            raise ValueError(f"Le texte doit être une string, reçu : {type(text)}")
        
        # Si texte vide, retourne directement
        if not text.strip():
            return ""
        
        # Log avant nettoyage (debug)
        original_length = len(text)
        logger.debug(f"Nettoyage texte ({original_length} caractères)...")
        
      
        # ÉTAPE 2 : SUPPRESSION URLs
      
        
        if self.remove_urls:
            text = self._remove_urls(text)
        
      
        # ÉTAPE 3 : SUPPRESSION EMAILS
      
        
        if self.remove_emails:
            text = self._remove_emails(text)
        
      
        # ÉTAPE 4 : NORMALISATION ESPACES
      
        
        if self.remove_extra_spaces:
            text = self._normalize_spaces(text)
        
      
        # ÉTAPE 5 : LOWERCASE (OPTIONNEL, DÉCONSEILLÉ)
      
        
        if self.lowercase:
            # ATTENTION : Transformers gère mieux la casse originale
            # "SUPER" a une connotation différente de "super"
            text = text.lower()
            logger.warning("Lowercase activé - peut réduire la précision des Transformers")
        
      
        # ÉTAPE 6 : TRIM FINAL
      
        
        text = text.strip()
        
        # Log après nettoyage
        final_length = len(text)
        removed_chars = original_length - final_length
        
        if removed_chars > 0:
            logger.debug(
                f"Nettoyage terminé : {removed_chars} caractères supprimés "
                f"({original_length} → {final_length})"
            )
        
        return text
    
    def _remove_urls(self, text: str) -> str:
        """
        supprimer les urls
        """
        
        text = self._url_pattern.sub(' ', text)
        return text
    
    def _remove_emails(self, text: str) -> str:
        """
         Supprimer les emails
        """
        
        text = self._email_pattern.sub(' ', text)
        
        return text
    
    def _normalize_spaces(self, text: str) -> str:
        """
        Normaliser les espaces
        """
        
        # Remplace tous types d'espaces par espace simple
        # \s = espace, tab, newline, etc.
        text = self._multiple_spaces_pattern.sub(' ', text)
        
        return text
    
    def clean_batch(self, texts: list[str]) -> list[str]:
        """
        Faires l'analyse sur un ensemble données de textes
        """
        
        logger.info(f"Nettoyage batch de {len(texts)} textes...")
        
        clean_texts = []
        errors_count = 0
        
        for i, text in enumerate(texts):
            try:
                clean_text = self.clean(text)
                clean_texts.append(clean_text)
            
            except Exception as e:
                logger.error(f"Erreur nettoyage texte #{i + 1} : {e}")
                errors_count += 1
                # Fallback : Retourne texte original
                clean_texts.append(text if isinstance(text, str) else "")
        
        logger.info(
            f"Batch nettoyé : {len(clean_texts)} succès, {errors_count} erreurs"
        )
        
        return clean_texts
    
    def get_cleaning_stats(self, text: str) -> dict:
        """
        Analyse un texte et retourne des statistiques de nettoyage
        
    
        """
        
        original_text = text
        original_length = len(text)
        
        # Compte les URLs
        urls_found = len(self._url_pattern.findall(text))
        
        # Compte les emails
        emails_found = len(self._email_pattern.findall(text))
        
        # Nettoie le texte
        cleaned_text = self.clean(text)
        cleaned_length = len(cleaned_text)
        
        # Compte les espaces supprimés
        original_spaces = original_text.count('  ')  # Double espaces+
        
        return {
            'original_length': original_length,
            'cleaned_length': cleaned_length,
            'removed_chars': original_length - cleaned_length,
            'urls_found': urls_found,
            'emails_found': emails_found,
            'extra_spaces_removed': original_spaces,
            'cleaned_text': cleaned_text
        }
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return (
            f"TextCleaner("
            f"urls={self.remove_urls}, "
            f"emails={self.remove_emails}, "
            f"lowercase={self.lowercase}"
            f")"
        )


# FONCTION UTILITAIRE (Usage Simple)
# Instance globale
_cleaner_instance = None

def clean_text(text: str) -> str:
    
    
    global _cleaner_instance
    if _cleaner_instance is None:
        _cleaner_instance = TextCleaner()
    return _cleaner_instance.clean(text)