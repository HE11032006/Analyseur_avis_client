"""
VADER Sentiment Analyzer
========================

Analyseur de sentiment basé sur VADER (VADER).
"""

import logging
from typing import Dict, Any, Optional

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from src.core.analyseur_sentiment.analyzer import (
    SentimentAnalyzer,
    PredictionError
)
from src.config.settings import get_config

logger = logging.getLogger(__name__)



# CLASSE PRINCIPALE


class VADERAnalyzer(SentimentAnalyzer):
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        # Appelle le constructeur parent
        super().__init__(config)
        
        # Charge la config spécifique VADER
        if not self.config:
            self.config = {
                'positive_threshold': get_config('sentiment.thresholds.positive', 0.05),
                'negative_threshold': get_config('sentiment.thresholds.negative', -0.05)
            }
        
        try:
            # Initialise VADER
            # ATTENTION : Télécharge vader_lexicon si pas déjà fait
            self.vader = SentimentIntensityAnalyzer()
            logger.info("VADER Analyzer initialisé avec succès")
        
        except Exception as e:
            # Si échec (ressources NLTK manquantes)
            logger.error(f"Erreur initialisation VADER : {e}")
            logger.info("Téléchargement automatique des ressources VADER...")
            
            # Tente de télécharger automatiquement
            try:
                import nltk
                nltk.download('vader_lexicon', quiet=True)
                self.vader = SentimentIntensityAnalyzer()
                logger.info("Ressources VADER téléchargées et initialisées")
            
            except Exception as e2:
                error_msg = (
                    f"Impossible d'initialiser VADER : {e2}. "
                    f"Installez les ressources avec : "
                    f"python -m nltk.downloader vader_lexicon"
                )
                logger.error(error_msg)
                raise RuntimeError(error_msg)
    
    def analyze(self, text: str, language: str = 'en') -> Dict[str, Any]:
        
        
        # ÉTAPE 1 : VALIDATION
        # Valide via la méthode héritée
        self.validate_input(text, language)
        
        
        # ÉTAPE 2 : AVERTISSEMENT LANGUE
        # VADER = anglais uniquement
        if language != 'en':
            logger.warning(
                f"VADER est optimisé pour l'anglais, "
                f"mais texte en '{language}' détecté. "
                f"Résultats probablement peu fiables."
            )
        
        
        # ÉTAPE 3 : ANALYSE VADER
        try:
            # Appelle VADER
            # Retourne : {'neg': 0.0, 'neu': 0.254, 'pos': 0.746, 'compound': 0.8633}
            scores = self.vader.polarity_scores(text)
            
            logger.debug(f"VADER scores bruts : {scores}")
            
        except Exception as e:
            error_msg = f"Erreur lors de l'analyse VADER : {e}"
            logger.error(error_msg)
            raise PredictionError(error_msg)
        
        
        # ÉTAPE 4 : EXTRACTION COMPOUND SCORE
        # Compound score = métrique principale de VADER
        # Prend en compte :
        # - Proportion pos/neg
        # - Intensité (!!!,  CAPS)
        # - Contexte (négation, "but")
        compound_score = scores['compound']
        
        
        # ÉTAPE 5 : CLASSIFICATION
        
        
        # Utilise la méthode héritée avec les seuils configurés
        sentiment = self.classify(compound_score)
        
        
        # ÉTAPE 6 : CALCUL DE CONFIANCE
        confidence = abs(compound_score)
        
        
        # ÉTAPE 7 : CONSTRUCTION DU RÉSULTAT

        result = {
            'score': compound_score,
            'sentiment': sentiment,
            'confidence': confidence,
            'analyzer': self.get_name(),
            'language': language,
            'raw_scores': scores  # Scores détaillés VADER
        }
        
        logger.debug(
            f"Analyse VADER terminée : {sentiment} "
            f"(score={compound_score:.3f}, confidence={confidence:.2f})"
        )
        
        return result
    
    def get_name(self) -> str:
        #retourne nom de l'analyseur trasfromer ou vader
        return "VADER"
    
    def is_available(self) -> bool:
        #vérifie si vader existe
        try:
            # Test rapide
            test_result = self.vader.polarity_scores("test")
            return 'compound' in test_result
        
        except Exception as e:
            logger.error(f"VADER non disponible : {e}")
            return False
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return f"VADERAnalyzer(thresholds={self.config})"