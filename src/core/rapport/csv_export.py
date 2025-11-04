"""
CSV Exporter
============

Exporte les résultats d'analyse au format CSV.

Fonctionnalités :
- Génère results.csv avec sentiment_final
- Préserve toutes les colonnes originales
- Gère l'encodage UTF-8 avec BOM (Excel-friendly)

"""

import csv
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from src.config.settings import get_config

logger = logging.getLogger(__name__)



# CLASSE PRINCIPALE


class CSVExporter:
    """
    Exporteur de résultats au format CSV
    
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialise l'exporteur CSV
        
        Args:
            config (Dict, optional) : Configuration
        """
        self.config = config or {}
        
        # Charge la config
        # utf-8-sig = UTF-8 avec BOM (Excel le reconnaît mieux)
        self.encoding = get_config('output.csv.encoding', 'utf-8-sig')
        self.delimiter = get_config('output.csv.delimiter', ',')
        
        logger.info(f"CSVExporter initialisé - Encodage: {self.encoding}")
    
    def export(
        self,
        original_reviews: List[Dict[str, Any]],
        analysis_results: List[Dict[str, Any]],
        output_path: str
    ) -> None:
        """
        Exporte les résultats avec les reviews originales
       
        """
        
        # Validation
        if len(original_reviews) != len(analysis_results):
            raise ValueError(
                f"Nombre de reviews ({len(original_reviews)}) != "
                f"nombre de résultats ({len(analysis_results)})"
            )
        
        if not original_reviews:
            logger.warning("Aucune review à exporter")
            return
        
        logger.info(f"Export de {len(original_reviews)} reviews vers CSV...")
        
        # Crée le dossier parent si nécessaire
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
       
        # FUSION DES DONNÉES
       
        
        combined_data = []
        for original, result in zip(original_reviews, analysis_results):
            # Copie la review originale
            row = original.copy()
            
            # Ajoute les résultats d'analyse
            row['sentiment_final'] = result.get('sentiment', 'INCONNU')
            row['confidence_score'] = result.get('confidence', 0)
            row['sentiment_score'] = result.get('score', 0)
            row['detected_language'] = result.get('language', 'unknown')
            row['analyzer_used'] = result.get('analyzer', 'unknown')
            
            combined_data.append(row)
        
       
        # DÉTERMINATION DES COLONNES
       
        
        # Toutes les clés présentes dans les données
        all_keys = set()
        for row in combined_data:
            all_keys.update(row.keys())
        
        # Ordre des colonnes : Originales d'abord, puis ajoutées
        fieldnames = []
        
        # Colonnes originales (review_id, review_text en premier)
        priority_cols = ['review_id', 'review_text']
        for col in priority_cols:
            if col in all_keys:
                fieldnames.append(col)
                all_keys.remove(col)
        
        # Autres colonnes originales
        original_cols = sorted([k for k in all_keys if not k.startswith('sentiment') and not k.startswith('confidence') and not k.startswith('detected') and not k.startswith('analyzer')])
        fieldnames.extend(original_cols)
        
        # Colonnes ajoutées par l'analyse
        analysis_cols = ['sentiment_final', 'confidence_score', 'sentiment_score', 'detected_language', 'analyzer_used']
        for col in analysis_cols:
            if col in all_keys or col in [r for row in combined_data for r in row.keys()]:
                if col not in fieldnames:
                    fieldnames.append(col)
        
       
        # ÉCRITURE DU CSV
       
        
        try:
            with open(output_path, 'w', newline='', encoding=self.encoding) as csvfile:
                writer = csv.DictWriter(
                    csvfile,
                    fieldnames=fieldnames,
                    delimiter=self.delimiter,
                    extrasaction='ignore'  # Ignore les clés supplémentaires
                )
                
                # Écrit l'en-tête
                writer.writeheader()
                
                # Écrit les données
                writer.writerows(combined_data)
            
            logger.info(f"✓ CSV exporté : {output_path} ({len(combined_data)} lignes)")
        
        except Exception as e:
            logger.error(f"Erreur export CSV : {e}")
            raise IOError(f"Impossible d'exporter le CSV : {e}")
    
    def __repr__(self) -> str:
        return f"CSVExporter(encoding={self.encoding}, delimiter={self.delimiter})"