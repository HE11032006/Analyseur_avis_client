"""
Hybrid Sentiment Analyzer
************************

Mode d'analyse hybrid qui combine les transforemeurs et vader seulement dans e cas de l'anglais
"""

import logging
from typing import Dict, Any, Optional, List
from enum import Enum

from src.core.analyseur_sentiment.analyzer import (
    SentimentAnalyzer,
    AnalysisError
)
from src.core.analyseur_sentiment.transformer_analyzer import TransformerAnalyzer
from src.core.analyseur_sentiment.vader_analyzer import VADERAnalyzer
from src.config.settings import get_config

logger = logging.getLogger(__name__)



# ENUMS


class HybridStrategy(Enum):
    """Stratégies de combinaison"""
    FALLBACK = "fallback"      # Transformers puis VADER si échec
    WEIGHTED = "weighted"      # Moyenne pondérée
    CONFIDENCE = "confidence"  # Garde le plus confiant



# CLASSE PRINCIPALE


class HybridAnalyzer(SentimentAnalyzer):
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        strategy: str = "fallback"
    ):
        
        super().__init__(config)
        
        # Charge la config
        if not self.config:
            self.config = {
                'positive_threshold': get_config('sentiment.thresholds.positive', 0.05),
                'negative_threshold': get_config('sentiment.thresholds.negative', -0.05),
                'strategy': strategy,
                'transformer_weight': 0.7,  # Poids Transformers (70%)
                'vader_weight': 0.3,        # Poids VADER (30%)
                'confidence_threshold': 0.6,  # Seuil pour stratégie CONFIDENCE
            }

    
        
        # Stratégie de combinaison
        try:
            self.strategy = HybridStrategy(self.config.get('strategy', strategy))
        except ValueError:
            logger.warning(f"Stratégie '{strategy}' invalide, utilisation 'fallback'")
            self.strategy = HybridStrategy.FALLBACK
        
        # Poids pour stratégie WEIGHTED
        self.transformer_weight = self.config.get('transformer_weight', 0.7)
        self.vader_weight = self.config.get('vader_weight', 0.3)
        
        # Seuil de confiance
        self.confidence_threshold = self.config.get('confidence_threshold', 0.6)
        
        # Initialise les analyseurs
        self._init_analyzers()
        
        logger.info(
            f"HybridAnalyzer initialisé - "
            f"Stratégie: {self.strategy.value}, "
            f"Transformers disponible: {self.transformer_available}, "
            f"VADER disponible: {self.vader_available}"
        )
    
    def _init_analyzers(self):
        
        # Initialise Transformers
        try:
            configT = {
                "device": "cpu",
                "use_cache": True,
                "low_memory_mode": False,
                "max_length": 512,
                "french_model": "tblard/tf-allocine",
                "english_model": "distilbert-base-uncased-finetuned-sst-2-english",
                "positive_threshold": 0.05,
                "negative_threshold": -0.05
            }

            self.transformer = TransformerAnalyzer(config=configT)
            self.transformer_available = self.transformer.is_available()
            
            if self.transformer_available:
                logger.info("✓ TransformerAnalyzer initialisé")
            else:
                logger.warning("⚠ TransformerAnalyzer non disponible")
        
        except Exception as e:
            logger.error(f"Erreur initialisation Transformers : {e}")
            self.transformer = None
            self.transformer_available = False
        
        # Initialise VADER
        try:
            self.vader = VADERAnalyzer(self.config)
            self.vader_available = self.vader.is_available()
            
            if self.vader_available:
                logger.info("✓ VADERAnalyzer initialisé")
            else:
                logger.warning("⚠ VADERAnalyzer non disponible")
        
        except Exception as e:
            logger.error(f"Erreur initialisation VADER : {e}")
            self.vader = None
            self.vader_available = False
        
        # Vérifie qu'au moins un analyseur est disponible
        if not self.transformer_available and not self.vader_available:
            raise AnalysisError(
                "Aucun analyseur disponible ! "
                "Impossible d'initialiser HybridAnalyzer."
            )
    
    def analyze(self, text: str, language: str = 'fr') -> Dict[str, Any]:
        """
        Analyse le sentiment avec stratégie hybride
       
        """
        
        # Validation
        self.validate_input(text, language)
        
        # Exécute selon stratégie
        if self.strategy == HybridStrategy.FALLBACK:
            return self._analyze_fallback(text, language)
        
        elif self.strategy == HybridStrategy.WEIGHTED:
            return self._analyze_weighted(text, language)
        
        elif self.strategy == HybridStrategy.CONFIDENCE:
            return self._analyze_confidence(text, language)
        
        else:
            # Ne devrait jamais arriver
            raise AnalysisError(f"Stratégie inconnue : {self.strategy}")
    
    def _analyze_fallback(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        """
        FALLBACK au cas ou transfermeurs ne marche pas, on prends vader
    
        """
        analyzers_used = []
        
        
        # TENTATIVE 1 : TRANSFORMERS
        
        
        if self.transformer_available:
            try:
                logger.debug("Tentative analyse avec Transformers...")
                result = self.transformer.analyze(text, language)
                
                # Ajoute métadonnées
                result['strategy'] = 'fallback'
                result['analyzers_used'] = ['TransformerAnalyzer']
                result['fallback_triggered'] = False
                
                logger.debug("✓ Analyse Transformers réussie")
                return result
            
            except Exception as e:
                logger.warning(
                    f"Transformers a échoué : {e} - "
                    f"Fallback vers VADER"
                )
        
        else:
            logger.info("Transformers non disponible, utilisation VADER")
        
        
        # TENTATIVE 2 : VADER (FALLBACK)
        if self.vader_available:
            try:
                logger.debug("Analyse avec VADER (fallback)...")
                
                # VADER marche mieux en anglais
                if language != 'en':
                    logger.warning(
                        f"VADER optimisé pour anglais, "
                        f"texte en {language} - résultats approximatifs"
                    )
                
                result = self.vader.analyze(text, language)
                
                # Ajoute métadonnées
                result['strategy'] = 'fallback'
                result['analyzers_used'] = ['VADERAnalyzer']
                result['fallback_triggered'] = True
                
                logger.debug("✓ Analyse VADER réussie (fallback)")
                return result
            
            except Exception as e:
                logger.error(f"VADER a échoué : {e}")
                raise AnalysisError(
                    f"Tous les analyseurs ont échoué. "
                    f"Transformers: indisponible, VADER: {e}"
                )
        
        else:
            raise AnalysisError("Aucun analyseur disponible pour fallback")
    
    def _analyze_weighted(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        
        results = []
        analyzers_used = []
        
        
        # ANALYSE 1 : TRANSFORMERS
        
        
        transformer_result = None
        if self.transformer_available:
            try:
                transformer_result = self.transformer.analyze(text, language)
                results.append(transformer_result)
                analyzers_used.append('TransformerAnalyzer')
                logger.debug(
                    f"Transformers: {transformer_result['sentiment']} "
                    f"(score={transformer_result['score']:.3f})"
                )
            except Exception as e:
                logger.warning(f"Transformers échoué : {e}")
        
        
        # ANALYSE 2 : VADER
        
        
        vader_result = None
        if self.vader_available:
            try:
                vader_result = self.vader.analyze(text, language)
                results.append(vader_result)
                analyzers_used.append('VADERAnalyzer')
                logger.debug(
                    f"VADER: {vader_result['sentiment']} "
                    f"(score={vader_result['score']:.3f})"
                )
            except Exception as e:
                logger.warning(f"VADER échoué : {e}")
        
        
        # VÉRIFICATION
        if len(results) == 0:
            raise AnalysisError("Aucun analyseur n'a pu analyser le texte")
        
        if len(results) == 1:
            # Un seul analyseur disponible, retourne son résultat
            result = results[0]
            result['strategy'] = 'weighted'
            result['analyzers_used'] = analyzers_used
            result['note'] = "Un seul analyseur disponible"
            return result
        
        
        # COMBINAISON : MOYENNE PONDÉRÉE
        # Calcule le score combiné
        combined_score = (
            transformer_result['score'] * self.transformer_weight +
            vader_result['score'] * self.vader_weight
        )
        
        # Calcule la confiance combinée
        combined_confidence = (
            transformer_result['confidence'] * self.transformer_weight +
            vader_result['confidence'] * self.vader_weight
        )
        
        # Classification
        sentiment = self.classify(combined_score)
        
        logger.info(
            f"Score combiné : {combined_score:.3f} "
            f"(Transformer={transformer_result['score']:.3f} × {self.transformer_weight}, "
            f"VADER={vader_result['score']:.3f} × {self.vader_weight})"
        )
        
        # Résultat final
        return {
            'score': combined_score,
            'sentiment': sentiment,
            'confidence': combined_confidence,
            'analyzer': self.get_name(),
            'strategy': 'weighted',
            'analyzers_used': analyzers_used,
            'language': language,
            'individual_results': {
                'transformer': transformer_result,
                'vader': vader_result
            },
            'weights': {
                'transformer': self.transformer_weight,
                'vader': self.vader_weight
            }
        }
    
    def _analyze_confidence(
        self,
        text: str,
        language: str
    ) -> Dict[str, Any]:
        """
       ça garde le resultat le plus confiant (transformer ou vader)
        """
        results = []
        
        # Analyse avec les deux si disponibles
        if self.transformer_available:
            try:
                transformer_result = self.transformer.analyze(text, language)
                results.append(('TransformerAnalyzer', transformer_result))
            except Exception as e:
                logger.warning(f"Transformers échoué : {e}")
        
        if self.vader_available:
            try:
                vader_result = self.vader.analyze(text, language)
                results.append(('VADERAnalyzer', vader_result))
            except Exception as e:
                logger.warning(f"VADER échoué : {e}")
        
        if len(results) == 0:
            raise AnalysisError("Aucun analyseur disponible")
        
        if len(results) == 1:
            # Un seul disponible
            analyzer_name, result = results[0]
            result['strategy'] = 'confidence'
            result['analyzers_used'] = [analyzer_name]
            result['selected_by'] = 'only_available'
            return result
        
        # Compare les confiances
        transformer_name, transformer_result = results[0]
        vader_name, vader_result = results[1]
        
        transformer_conf = transformer_result['confidence']
        vader_conf = vader_result['confidence']
        
        # Choix du meilleur
        if abs(transformer_conf - vader_conf) < 0.1:
            # Confiances similaires → privilégie Transformers
            selected = transformer_result
            selected_name = transformer_name
            reason = 'similar_confidence_prefer_transformer'
        elif transformer_conf > vader_conf:
            selected = transformer_result
            selected_name = transformer_name
            reason = 'higher_confidence'
        else:
            selected = vader_result
            selected_name = vader_name
            reason = 'higher_confidence'
        
        logger.info(
            f"Sélection {selected_name} "
            f"(confiance={selected['confidence']:.2%}) "
            f"vs autre ({min(transformer_conf, vader_conf):.2%})"
        )
        
        # Ajoute métadonnées
        selected['strategy'] = 'confidence'
        selected['analyzers_used'] = [selected_name]
        selected['selected_by'] = reason
        selected['other_confidence'] = {
            'transformer': transformer_conf,
            'vader': vader_conf
        }
        
        return selected
    
    def get_name(self) -> str:
        """Retourne le nom de l'analyseur"""
        return "HybridAnalyzer"
    
    def is_available(self) -> bool:
        """Vérifie si au moins un analyseur est disponible"""
        return self.transformer_available or self.vader_available
    
    def get_available_analyzers(self) -> List[str]:
        """Retourne la liste des analyseurs disponibles"""
        available = []
        if self.transformer_available:
            available.append('TransformerAnalyzer')
        if self.vader_available:
            available.append('VADERAnalyzer')
        return available
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return (
            f"HybridAnalyzer("
            f"strategy={self.strategy.value}, "
            f"transformer={self.transformer_available}, "
            f"vader={self.vader_available}"
            f")"
        )