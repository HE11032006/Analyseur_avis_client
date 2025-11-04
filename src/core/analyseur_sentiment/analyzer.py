"""
Analyser de sentiments Interface
=============================

INterface abstraite qui permet de gérer les analyseurs
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)



# INTERFACE ABSTRAITE


class SentimentAnalyzer(ABC):
    
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        
        self.config = config or {}
        logger.debug(f"{self.get_name()} initialisé")
    
    @abstractmethod
    def analyze(self, text: str, language: str = 'fr') -> Dict[str, Any]:
       
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        
        pass
    
    def classify(self, score: float) -> str:
        
        # Récupère les seuils de la config (ou valeurs par défaut)
        positive_threshold = self.config.get('positive_threshold', 0.05)
        negative_threshold = self.config.get('negative_threshold', -0.05)
        
        if score >= positive_threshold:
            return 'POSITIF'
        elif score <= negative_threshold:
            return 'NÉGATIF'
        else:
            return 'NEUTRE'
    
    def validate_input(self, text: str, language: str) -> None:
        
        if not text or not isinstance(text, str):
            raise ValueError("Le texte doit être une chaîne non vide")
        
        if not text.strip():
            raise ValueError("Le texte ne peut pas être vide après nettoyage")
        
        # Liste des langues supportées (peut être étendue)
        supported_languages = ['fr', 'en']
        if language not in supported_languages:
            logger.warning(
                f"Langue '{language}' non supportée, "
                f"langues supportées : {supported_languages}"
            )
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return f"{self.get_name()}(config={self.config})"



# EXCEPTIONS CUSTOM


class AnalysisError(Exception):
    """Exception de base pour erreurs d'analyse"""
    pass


class ModelLoadError(AnalysisError):
    """Erreur lors du chargement d'un modèle"""
    pass


class PredictionError(AnalysisError):
    """Erreur lors de la prédiction"""
    pass