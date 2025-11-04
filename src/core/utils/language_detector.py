"""
Language Detector
Détecte automatiquement la langue d'un texte (français/anglais)
"""

import logging
from typing import Dict, Optional, Any
from langdetect import detect, DetectorFactory, LangDetectException

from src.config.settings import get_config

# Fixe le seed pour des résultats reproductibles
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


class LanguageDetectionError(Exception):
    """Exception levée quand la détection de langue échoue"""
    pass 

class LanguageDetector:
    """
    Détecteur de langue pour textes français/anglais
    """
    
    def __init__(self):
        """Initialise le détecteur avec la configuration"""
        self.supported_languages = get_config("language.supported", ["fr", "en"])
        self.default_language = get_config("language.default", "fr")
        self.confidence_threshold = get_config("language.confidence_threshold", 0.7)
        
        logger.info(
            f"LanguageDetector initialisé - Langues supportées: {self.supported_languages}"
        )
    
    def detect(self, text: str) -> Dict[str, Any]:
        """
        Détecte la langue d'un texte
        """
        # Validation du texte
        if not text or not isinstance(text, str) or not text.strip():
            raise LanguageDetectionError("Le texte doit être une chaîne non vide et significative.")

        
        text = text.strip()
        
        if len(text) < 3:
            logger.warning(
                f"Texte trop court ({len(text)} caractères) - "
                f"Utilisation langue par défaut: {self.default_language}"
            )
            return self._create_result(
                language=self.default_language,
                confidence = min(0.95, 0.5 + len(text) / 200), # confidence=0.5,
                fallback_used=True
            )
        
        try:
            # Détection avec langdetect
            detected_lang = detect(text)
            
            logger.debug(f"Langue détectée: {detected_lang} pour texte: '{text[:50]}...'")
            
            # Vérifie si la langue est supportée
            if detected_lang in self.supported_languages:
                return self._create_result(
                    language=detected_lang,
                    confidence=0.95,  # langdetect ne donne pas de score, on estime
                    fallback_used=False
                )
            else:
                logger.warning(
                    f"Langue non supportée détectée: {detected_lang} - "
                    f"Utilisation de {self.default_language}"
                )
                return self._create_result(
                    language=self.default_language,
                    confidence=0.6,
                    fallback_used=True
                )
        
        except LangDetectException as e:
            logger.error(f"Erreur lors de la détection de langue: {e}")
            return self._create_result(
                language=self.default_language,
                confidence=0.5,
                fallback_used=True
            )
        
        except Exception as e:
            logger.error(f"Erreur inattendue lors de la détection: {e}")
            raise LanguageDetectionError(f"Erreur de détection: {e}")
    
    def _create_result(
        self,
        language: str,
        confidence: float,
        fallback_used: bool
    ) -> Dict[str, any]:
        """
        Crée le dictionnaire de résultat standardisé
        """
        is_supported = language in self.supported_languages
        
        return {
            'language': language,
            'confidence': confidence,
            'is_supported': is_supported,
            'fallback_used': fallback_used
        }
    
    def is_french(self, text: str) -> bool:
        """
        Vérifie si le texte est en français
        
        Args:
            text: Texte à vérifier
        
        Returns:
            True si français, False sinon
        """
        result = self.detect(text)
        return result['language'] == 'fr'
    
    def is_english(self, text: str) -> bool:
        """
        Vérifie si le texte est en anglais
        
        Returns:
            True si anglais, False sinon
        """
        result = self.detect(text)
        return result['language'] == 'en'
    
    def get_language_name(self, lang_code: str) -> str:
        """
        Convertit le code langue en nom complet
        
        Args:
            lang_code: Code langue ('fr', 'en')
        
        Returns:
            Nom de la langue
        """
        language_names = {
            'fr': 'Français',
            'en': 'English'
        }
        return language_names.get(lang_code, lang_code.upper())
    
    def __repr__(self) -> str:  
        """Récupère l'information de la langue supportée et la langue par défaut"""
        return (
            f"LanguageDetector(supported={self.supported_languages}, "
            f"default={self.default_language})"
        )
        