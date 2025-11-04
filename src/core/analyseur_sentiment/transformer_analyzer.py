"""
Transformer Sentiment Analyzer
===============================

Analyseur de sentiment basé sur des modèles Transformer.
"""

import logging
from typing import Dict, Any, Optional, List
import time

from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
import torch

from src.core.analyseur_sentiment.analyzer import (
    SentimentAnalyzer,
    ModelLoadError,
    PredictionError
)
from src.config.settings import get_config

logger = logging.getLogger(__name__)


class TransformerAnalyzer(SentimentAnalyzer):
    
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
       
        super().__init__(config)
        
        # Charge la config depuis settings.yaml
        if not self.config:
            self.config = {
                'positive_threshold': get_config('sentiment.thresholds.positive', 0.05),
                'negative_threshold': get_config('sentiment.thresholds.negative', -0.05),
                'french_model': get_config('transformers.french.model_name', 'tblard/tf-allocine'),
                'english_model': get_config('transformers.english.model_name', 
                                           'distilbert-base-uncased-finetuned-sst-2-english'),
                'device': get_config('transformers.french.device', 'cpu'),
                'max_length': get_config('transformers.french.max_length', 512),
                'use_cache': get_config('transformers.performance.use_cache', True),
                'low_memory_mode': get_config('transformers.performance.low_memory_mode', False)
            }
        
        # Device (CPU ou GPU)
        # POURQUOI détecter CUDA ?
        # - GPU = 5-10x plus rapide
        # - Mais pas toujours disponible
        if self.config['device'] == 'cpu':
            self.device = 'cpu'
        else:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        if self.device == 'cpu':
            logger.info("Utilisation du CPU pour l'inférence (GPU non disponible ou désactivé)")
        else:
            logger.info(f"Utilisation du GPU : {torch.cuda.get_device_name(0)}")
        
        # Modèles (lazy loading)
        self.french_model = None
        self.english_model = None
        
        # Options
        self.use_cache = self.config['use_cache']
        self.low_memory_mode = self.config['low_memory_mode']
        
        # Cache de résultats (si activé)
        # POURQUOI un cache ?
        # - Textes identiques analysés plusieurs fois
        # - Économise du temps CPU
        # - LRU = garde les 100 derniers
        if self.use_cache:
            from functools import lru_cache
            # On wrappera la méthode analyze dans un cache
            self._cache = {}
            self._cache_max_size = get_config('transformers.performance.cache_size', 100)
        
        logger.info(
            f"TransformerAnalyzer initialisé - "
            f"Device: {self.device}, "
            f"Low memory: {self.low_memory_mode}, "
            f"Cache: {self.use_cache}"
        )
    
    def _load_french_model(self):
        """charge le modèle français (CamemBERT)"""
        if self.french_model is not None:
            return  # Déjà chargé
        
        logger.info("Chargement du modèle français (CamemBERT)...")
        start_time = time.time()
        
        try:
            model_name = self.config['french_model']
            
            #Ici il est question de pytorch
            if 'tf-' in model_name.lower() or 'tf_' in model_name.lower():
                    logger.warning(
                        f"Modèle TensorFlow détecté ({model_name}). "
                        f"Utilisation du modèle PyTorch alternatif."
                    )
                    model_name = "cmarkea/distilcamembert-base-sentiment"
            
            # Chargement du modèle
            self.french_model = pipeline(
                "sentiment-analysis",
                model=model_name,
                device=0 if self.device == 'cuda' else -1,  # -1 = CPU
                max_length=self.config['max_length'],
                truncation=True,
                framework="pt" # pytorch or pyTorch
            )
            
            load_time = time.time() - start_time
            logger.info(f"✓ Modèle français chargé en {load_time:.2f}s")
        
        except Exception as e:
            error_msg = f"Erreur chargement modèle français : {e}"
            logger.error(error_msg)
            raise ModelLoadError(error_msg)
    
    def _load_english_model(self):
        """
        Charge le modèle anglais (DistilBERT)
        
        POURQUOI DistilBERT ?
        - 40% plus rapide que BERT
        - 97% de la performance de BERT
        - Plus léger (268MB vs 440MB)
        
        Raises:
            ModelLoadError : Si chargement échoue
        """
        if self.english_model is not None:
            return  # Déjà chargé
        
        logger.info("Chargement du modèle anglais (DistilBERT)...")
        start_time = time.time()
        
        try:
            model_name = self.config['english_model']
            
            self.english_model = pipeline(
                "sentiment-analysis",
                model=model_name,
                device=0 if self.device == 'cuda' else -1,
                max_length=self.config['max_length'],
                truncation=True,
                framework="pt" # pytorch or pyTorch
            )
            
            load_time = time.time() - start_time
            logger.info(f"✓ Modèle anglais chargé en {load_time:.2f}s")
        
        except Exception as e:
            error_msg = f"Erreur chargement modèle anglais : {e}"
            logger.error(error_msg)
            raise ModelLoadError(error_msg)
    
    def _unload_model(self, language: str):
        """
        Décharge un modèle de la mémoire (mode low memory)
        
        POURQUOI décharger ?
        - Économise RAM (libère 500-900MB)
        - Utile si RAM < 8GB
        - Trade-off : Performance vs Mémoire
        
        Args:
            language (str) : 'fr' ou 'en'
        """
        if not self.low_memory_mode:
            return  # On garde les modèles en mémoire
        
        if language == 'fr' and self.french_model is not None:
            logger.debug("Déchargement modèle français (low memory mode)")
            del self.french_model
            self.french_model = None
            
            # Force garbage collection
            import gc
            gc.collect()
            
            # Clear CUDA cache si GPU
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        
        elif language == 'en' and self.english_model is not None:
            logger.debug("Déchargement modèle anglais (low memory mode)")
            del self.english_model
            self.english_model = None
            
            import gc
            gc.collect()
            
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
    
    def analyze(self, text: str, language: str = 'fr') -> Dict[str, Any]:
        """
        Analyse le sentiment d'un texte avec Transformers
        
        Pipeline :
        1. Validation entrée
        2. Check cache (si activé)
        3. Sélection et chargement du modèle selon langue
        4. Tokenization automatique par le pipeline
        5. Prédiction du modèle
        6. Normalisation du score (-1 à 1)
        7. Classification
        8. Déchargement (si low memory)
        9. Mise en cache (si activé)
        
        Args:
            text (str) : Texte à analyser (nettoyé)
            language (str) : 'fr' ou 'en'
        
        Returns:
            Dict[str, Any] : Résultat d'analyse
                - score (float) : Score normalisé (-1 à 1)
                - sentiment (str) : POSITIF/NÉGATIF/NEUTRE
                - confidence (float) : Confiance du modèle (0 à 1)
                - analyzer (str) : "TransformerAnalyzer"
                - model_used (str) : Nom du modèle utilisé
                - language (str) : Langue
                - inference_time (float) : Temps d'inférence (ms)
        
        Raises:
            ValueError : Si entrée invalide
            PredictionError : Si prédiction échoue
        
        Example:
            >>> analyzer = TransformerAnalyzer()
            
            # Français
            >>> result = analyzer.analyze("Ce produit est génial!", "fr")
            >>> print(result['sentiment'])
            'POSITIF'
            
            # Anglais
            >>> result = analyzer.analyze("This product is amazing!", "en")
            >>> print(result['sentiment'])
            'POSITIF'
        """
        
        
        # ÉTAPE 1 : VALIDATION
        
        
        self.validate_input(text, language)
        
        
        # ÉTAPE 2 : CHECK CACHE
        
        
        if self.use_cache:
            cache_key = f"{language}:{text}"
            if cache_key in self._cache:
                logger.debug("Résultat trouvé dans le cache")
                return self._cache[cache_key].copy()
        
        
        # ÉTAPE 3 : SÉLECTION & CHARGEMENT DU MODÈLE
        
        
        try:
            if language == 'fr':
                self._load_french_model()
                model = self.french_model
                model_name = self.config['french_model']
            
            elif language == 'en':
                self._load_english_model()
                model = self.english_model
                model_name = self.config['english_model']
            
            else:
                # Langue non supportée → fallback anglais
                logger.warning(
                    f"Langue '{language}' non supportée directement, "
                    f"utilisation du modèle anglais"
                )
                self._load_english_model()
                model = self.english_model
                model_name = self.config['english_model']
        
        except ModelLoadError:
            # Impossible de charger le modèle
            raise
        
        
        # ÉTAPE 4-5 : PRÉDICTION
        
        
        try:
            start_time = time.time()
            
            # Appelle le pipeline Hugging Face
            # Retourne : [{'label': 'POSITIVE', 'score': 0.9998}]
            prediction = model(text)[0]
            
            inference_time = (time.time() - start_time) * 1000  # En ms
            
            logger.debug(
                f"Prédiction brute : {prediction['label']} "
                f"(score={prediction['score']:.4f}, "
                f"temps={inference_time:.1f}ms)"
            )
        
        except Exception as e:
            error_msg = f"Erreur lors de la prédiction : {e}"
            logger.error(error_msg)
            raise PredictionError(error_msg)
        
        
        # ÉTAPE 6 : NORMALISATION DU SCORE
        
        
        # PROBLÈME : Chaque modèle a ses propres labels
        # CamemBERT : '1 star', '2 stars', ..., '5 stars'
        # DistilBERT : 'NEGATIVE', 'POSITIVE'
        
        normalized_score, raw_label = self._normalize_score(
            prediction,
            model_name
        )
        
        
        # ÉTAPE 7 : CLASSIFICATION
        
        
        sentiment = self.classify(normalized_score)
        
        # Confiance = score du modèle (déjà entre 0 et 1)
        confidence = prediction['score']
        
        
        # ÉTAPE 8 : DÉCHARGEMENT (LOW MEMORY MODE)
        
        
        if self.low_memory_mode:
            self._unload_model(language)
        
        
        # ÉTAPE 9 : CONSTRUCTION DU RÉSULTAT
        
        
        result = {
            'score': normalized_score,
            'sentiment': sentiment,
            'confidence': confidence,
            'analyzer': self.get_name(),
            'model_used': model_name,
            'language': language,
            'inference_time_ms': round(inference_time, 2),
            'raw_prediction': {
                'label': raw_label,
                'score': prediction['score']
            }
        }
        
        
        # ÉTAPE 10 : MISE EN CACHE
        
        
        if self.use_cache:
            # Implémentation LRU simple
            if len(self._cache) >= self._cache_max_size:
                # Supprime la plus ancienne entrée
                first_key = next(iter(self._cache))
                del self._cache[first_key]
            
            self._cache[cache_key] = result.copy()
        
        logger.debug(
            f"Analyse terminée : {sentiment} "
            f"(score={normalized_score:.3f}, "
            f"confiance={confidence:.2f}, "
            f"temps={inference_time:.1f}ms)"
        )
        
        return result
    
    def _normalize_score(
        self,
        prediction: Dict[str, Any],
        model_name: str
    ) -> tuple[float, str]:
        """
        Normalise le score du modèle vers l'échelle -1 à 1
        
        POURQUOI normaliser ?
        - CamemBERT retourne '5 stars' (positif) ou '1 star' (négatif)
        - DistilBERT retourne 'POSITIVE' ou 'NEGATIVE'
        - On veut une échelle uniforme : -1 (négatif) à +1 (positif)
        
        Args:
            prediction (Dict) : Prédiction brute du modèle
            model_name (str) : Nom du modèle pour détecter le format
        
        Returns:
            tuple : (score_normalisé, label_brut)
        
        Example:
            # CamemBERT
            >>> _normalize_score({'label': '5 stars', 'score': 0.95}, '')
            (0.95, '5 stars')
            
            # DistilBERT
            >>> _normalize_score({'label': 'POSITIVE', 'score': 0.90}, 'distilbert...')
            (0.90, 'POSITIVE')
        """
        label = prediction['label']
        score = prediction['score']
        
        
        # CAS 1 : CamemBERT (sentiment allocine)
        
        
        if 'cmarkea' in model_name.lower() or 'distilcamembert' in model_name.lower():
            # Format : '1 star', '2 stars', '3 stars', '4 stars', '5 stars'
            # OU 'NEGATICE' , 'POSITIVE'

            label_upper = label.upper()
            
            if '5' in label or '4' in label or 'POSITIVE' in label_upper:
                # 4-5 étoiles = positif
                return score, label
            
            elif '1' in label or '2' in label or 'NEGATIVE' in label_upper:
                # 1-2 étoiles = négatif
                return -score, label
            else:
                # 3 étoiles = neutre
                return 0.0, label
        
        
        # CAS 2 : DistilBERT (sentiment standard)
        
        
        elif 'POSITIVE' in label.upper() or 'POS' in label.upper():
            return score, label
        
        elif 'NEGATIVE' in label.upper() or 'NEG' in label.upper():
            return -score, label
        
        
        # CAS 3 : Format inconnu (fallback)
        
        
        else:
            logger.warning(f"Format de label inconnu : {label}, tentative de parsing")
            
            # Heuristique : Cherche des mots-clés
            label_lower = label.lower()
            
            if any(word in label_lower for word in ['pos', 'good', 'great', '5', '4']):
                return score, label
            elif any(word in label_lower for word in ['neg', 'bad', 'poor', '1', '2']):
                return -score, label
            else:
                return 0.0, label
    
    def analyze_batch(
        self,
        texts: List[str],
        language: str = 'fr'
    ) -> List[Dict[str, Any]]:
        """
        Analyse un batch de textes (plus rapide)
        
        POURQUOI batch processing ?
        - Transformers optimisés pour traiter plusieurs textes ensemble
        - 3x plus rapide que boucle individuelle
        - Meilleure utilisation GPU
        
        Args:
            texts (List[str]) : Liste de textes à analyser
            language (str) : Langue des textes
        
        Returns:
            List[Dict] : Liste des résultats d'analyse
        
        Example:
            >>> analyzer = TransformerAnalyzer()
            >>> texts = ["Super!", "Nul!", "Moyen"]
            >>> results = analyzer.analyze_batch(texts, "fr")
            >>> len(results)
            3
        
        LIMITATION :
        - Tous les textes doivent être dans la même langue
        - Si textes trop longs, peut dépasser la RAM
        """
        logger.info(f"Analyse batch de {len(texts)} textes en {language}...")
        
        # Charge le modèle approprié
        if language == 'fr':
            self._load_french_model()
            model = self.french_model
            model_name = self.config['french_model']
        else:
            self._load_english_model()
            model = self.english_model
            model_name = self.config['english_model']
        
        try:
            start_time = time.time()
            
            # Analyse batch
            # IMPORTANT : Le pipeline gère automatiquement le batching
            predictions = model(texts)
            
            total_time = (time.time() - start_time) * 1000
            avg_time = total_time / len(texts)
            
            logger.info(
                f"Batch analysé en {total_time:.1f}ms "
                f"({avg_time:.1f}ms par texte en moyenne)"
            )
        
        except Exception as e:
            logger.error(f"Erreur analyse batch : {e}")
            raise PredictionError(f"Erreur batch : {e}")
        
        # Traite chaque prédiction
        results = []
        for text, prediction in zip(texts, predictions):
            normalized_score, raw_label = self._normalize_score(prediction, model_name)
            sentiment = self.classify(normalized_score)
            
            result = {
                'score': normalized_score,
                'sentiment': sentiment,
                'confidence': prediction['score'],
                'analyzer': self.get_name(),
                'model_used': model_name,
                'language': language,
                'raw_prediction': {
                    'label': raw_label,
                    'score': prediction['score']
                }
            }
            results.append(result)
        
        # Décharge si low memory
        if self.low_memory_mode:
            self._unload_model(language)
        
        return results
    
    def get_name(self) -> str:
        """Retourne le nom de l'analyseur"""
        return "TransformerAnalyzer"
    
    def is_available(self) -> bool:
        """
        Vérifie si les Transformers sont disponibles
        
        Returns:
            bool : True si au moins un modèle peut être chargé
        """
        try:
            # Test rapide : Essaie de charger DistilBERT (plus léger)
            self._load_english_model()
            return True
        except:
            return False
    
    def clear_cache(self):
        """Vide le cache de résultats"""
        if self.use_cache:
            self._cache.clear()
            logger.info("Cache vidé")
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return (
            f"TransformerAnalyzer("
            f"device={self.device}, "
            f"low_memory={self.low_memory_mode}, "
            f"french_loaded={self.french_model is not None}, "
            f"english_loaded={self.english_model is not None}"
            f")"
        )