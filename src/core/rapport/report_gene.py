"""
Report Generator
================

Génère des rapports statistiques d'analyse de sentiment.

Outputs :
- summary.json : Statistiques globales
- Métriques de distribution
- Métadonnées d'exécution


Date: October 2025
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

from src.config.settings import get_config

logger = logging.getLogger(__name__)



# CLASSE PRINCIPALE


class ReportGenerator:
    """
    Générateur de rapports statistiques
    
    Responsabilités :
    - Calculer les statistiques d'analyse
    - Générer summary.json
    - Formater les résultats
    - Ajouter métadonnées
    
    Attributes:
        output_format (str) : Format de sortie ('json' ou 'txt')
        include_metadata (bool) : Inclure métadonnées
    
    Example:
        >>> generator = ReportGenerator()
        >>> summary = generator.generate_summary(results)
        >>> generator.save_summary(summary, "data/output/summary.json")
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialise le générateur de rapports
        
        Args:
            config (Dict, optional) : Configuration
        """
        self.config = config or {}
        
        # Charge la config
        self.output_format = get_config('output.summary.format', 'json')
        self.include_metadata = get_config('output.summary.include_stats', True)
        self.indent = get_config('output.json.indent', 2)
        
        logger.info(f"ReportGenerator initialisé - Format: {self.output_format}")
    
    def generate_summary(
        self,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Génère un rapport statistique complet
        
        Calcule :
        - Distribution des sentiments
        - Scores moyens
        - Statistiques par langue
        - Métadonnées d'exécution
        
        Args:
            results (List[Dict]) : Liste des résultats d'analyse
                                  Chaque résultat contient :
                                  - sentiment, score, confidence, language
        
        Returns:
            Dict : Rapport complet
        
        Example:
            >>> results = [
            ...     {'sentiment': 'POSITIF', 'score': 0.8, 'confidence': 0.9, 'language': 'fr'},
            ...     {'sentiment': 'NÉGATIF', 'score': -0.6, 'confidence': 0.85, 'language': 'fr'}
            ... ]
            >>> summary = generator.generate_summary(results)
            >>> print(summary['sentiment_distribution']['positive']['count'])
            1
        """
        
        if not results or len(results) == 0:
            logger.warning("Aucun résultat à analyser")
            return self._create_empty_summary()
        
        logger.info(f"Génération du rapport pour {len(results)} résultats...")
        
        
        # MÉTADONNÉES
        
        
        metadata = {
            'total_reviews': len(results),
            'generation_date': datetime.now().isoformat(),
            'analyzer_version': get_config('app.version', '1.0.0')
        }
        
        
        # DISTRIBUTION DES SENTIMENTS
        
        
        sentiment_counts = {
            'positive': 0,
            'negative': 0,
            'neutral': 0
        }
        
        for result in results:
            sentiment = result.get('sentiment', 'NEUTRE').lower()
            if 'positif' in sentiment or 'positive' in sentiment:
                sentiment_counts['positive'] += 1
            elif 'négatif' in sentiment or 'negative' in sentiment:
                sentiment_counts['negative'] += 1
            else:
                sentiment_counts['neutral'] += 1
        
        total = len(results)
        sentiment_distribution = {
            'positive': {
                'count': sentiment_counts['positive'],
                'percentage': round((sentiment_counts['positive'] / total) * 100, 2)
            },
            'negative': {
                'count': sentiment_counts['negative'],
                'percentage': round((sentiment_counts['negative'] / total) * 100, 2)
            },
            'neutral': {
                'count': sentiment_counts['neutral'],
                'percentage': round((sentiment_counts['neutral'] / total) * 100, 2)
            }
        }
        
        
        # SCORES MOYENS
        
        
        all_scores = [r.get('score', 0) for r in results]
        positive_scores = [r['score'] for r in results if 'positif' in r.get('sentiment', '').lower() or 'positive' in r.get('sentiment', '').lower()]
        negative_scores = [r['score'] for r in results if 'négatif' in r.get('sentiment', '').lower() or 'negative' in r.get('sentiment', '').lower()]
        neutral_scores = [r['score'] for r in results if 'neutre' in r.get('sentiment', '').lower() or 'neutral' in r.get('sentiment', '').lower()]
        
        average_scores = {
            'overall': round(sum(all_scores) / len(all_scores), 4) if all_scores else 0,
            'positive_avg': round(sum(positive_scores) / len(positive_scores), 4) if positive_scores else 0,
            'negative_avg': round(sum(negative_scores) / len(negative_scores), 4) if negative_scores else 0,
            'neutral_avg': round(sum(neutral_scores) / len(neutral_scores), 4) if neutral_scores else 0
        }
        
        
        # CONFIANCE MOYENNE
        
        
        confidences = [r.get('confidence', 0) for r in results]
        average_confidence = round(sum(confidences) / len(confidences), 4) if confidences else 0
        
        
        # DISTRIBUTION PAR LANGUE
        
        
        language_counts = {}
        for result in results:
            lang = result.get('language', 'unknown')
            language_counts[lang] = language_counts.get(lang, 0) + 1
        
        
        # ANALYSEURS UTILISÉS
        
        
        analyzer_counts = {}
        for result in results:
            analyzer = result.get('analyzer', 'unknown')
            analyzer_counts[analyzer] = analyzer_counts.get(analyzer, 0) + 1
        
        
        # CONSTRUCTION DU RAPPORT
        
        
        summary = {
            'metadata': metadata,
            'sentiment_distribution': sentiment_distribution,
            'average_scores': average_scores,
            'average_confidence': average_confidence,
            'language_distribution': language_counts,
            'analyzer_distribution': analyzer_counts
        }
        
        logger.info(
            f"Rapport généré : "
            f"{sentiment_counts['positive']} positifs, "
            f"{sentiment_counts['negative']} négatifs, "
            f"{sentiment_counts['neutral']} neutres"
        )
        
        return summary
    
    def _create_empty_summary(self) -> Dict[str, Any]:
        """Crée un rapport vide"""
        return {
            'metadata': {
                'total_reviews': 0,
                'generation_date': datetime.now().isoformat(),
                'note': 'Aucun résultat à analyser'
            },
            'sentiment_distribution': {
                'positive': {'count': 0, 'percentage': 0},
                'negative': {'count': 0, 'percentage': 0},
                'neutral': {'count': 0, 'percentage': 0}
            },
            'average_scores': {
                'overall': 0,
                'positive_avg': 0,
                'negative_avg': 0,
                'neutral_avg': 0
            },
            'average_confidence': 0
        }
    
    def save_summary(
        self,
        summary: Dict[str, Any],
        output_path: str
    ) -> None:
        """
        Sauvegarde le rapport dans un fichier
        
        Args:
            summary (Dict) : Rapport à sauvegarder
            output_path (str) : Chemin du fichier de sortie
        
        Raises:
            IOError : Si erreur d'écriture
        """
        output_path = Path(output_path)
        
        # Crée le dossier parent si nécessaire
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            if self.output_format == 'json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(
                        summary,
                        f,
                        indent=self.indent,
                        ensure_ascii=False
                    )
            
            elif self.output_format == 'txt':
                with open(output_path, 'w', encoding='utf-8') as f:
                    self._write_txt_summary(f, summary)
            
            logger.info(f"✓ Rapport sauvegardé : {output_path}")
        
        except Exception as e:
            logger.error(f"Erreur sauvegarde rapport : {e}")
            raise IOError(f"Impossible de sauvegarder le rapport : {e}")
    
    def _write_txt_summary(self, file, summary: Dict[str, Any]) -> None:
        """Écrit le rapport au format texte"""
        file.write("="*60 + "\n")
        file.write("RAPPORT D'ANALYSE DE SENTIMENT\n")
        file.write("="*60 + "\n\n")
        
        # Métadonnées
        metadata = summary['metadata']
        file.write(f"Date : {metadata['generation_date']}\n")
        file.write(f"Total avis analysés : {metadata['total_reviews']}\n\n")
        
        # Distribution
        file.write("DISTRIBUTION DES SENTIMENTS\n")
        file.write("-"*60 + "\n")
        dist = summary['sentiment_distribution']
        file.write(f"Positifs : {dist['positive']['count']} ({dist['positive']['percentage']}%)\n")
        file.write(f"Négatifs : {dist['negative']['count']} ({dist['negative']['percentage']}%)\n")
        file.write(f"Neutres  : {dist['neutral']['count']} ({dist['neutral']['percentage']}%)\n\n")
        
        # Scores moyens
        file.write("SCORES MOYENS\n")
        file.write("-"*60 + "\n")
        scores = summary['average_scores']
        file.write(f"Score global : {scores['overall']:.4f}\n")
        file.write(f"Score positifs : {scores['positive_avg']:.4f}\n")
        file.write(f"Score négatifs : {scores['negative_avg']:.4f}\n")
        file.write(f"Score neutres : {scores['neutral_avg']:.4f}\n\n")
        
        file.write("="*60 + "\n")
    
    def __repr__(self) -> str:
        return f"ReportGenerator(format={self.output_format})"