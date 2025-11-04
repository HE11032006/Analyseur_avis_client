"""
Main CLI Application
====================

Point d'entrée principal pour l'interface ligne de commande.

Usage :
    python -m src.cli.main --input reviews.json --output-dir output/

"""

import sys
import argparse
from datetime import datetime
import time
import logging
from pathlib import Path
from src.config.settings import config, get_config
from src.cli.cli_uu import (
    print_banner, print_success, print_error, print_warning,
    print_info, print_step, print_progress_bar, print_summary_table,
    print_file_info, Colors
)


# CONFIGURATION DU LOGGING
def setup_logging(log_level: str, log_file: str):
    """
    Configure le système de logging
    
    Args:
        log_level (str) : Niveau de log (DEBUG, INFO, WARNING, ERROR)
        log_file (str) : Chemin du fichier de log
    """
    # Crée le dossier logs si nécessaire
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Format des logs
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configure le logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout) if log_level == 'DEBUG' else logging.NullHandler()
        ]
    )
    
    # Log de démarrage
    logger = logging.getLogger(__name__)
    logger.info("="*70)
    logger.info("Sentiment Analysis Engine - Démarrage")
    logger.info(f"Niveau de log : {log_level}")
    logger.info(f"Fichier de log : {log_file}")
    logger.info("="*70)

    
# PIPELINE PRINCIPAL
def run_pipeline(args):
    """
    Exécute le pipeline complet d'analyse
    
    """
    

    # Importer ici les modules lourds pour accélérer le --help
    from src.core.data_nettoyage.loader import DataLoader
    from src.core.data_nettoyage.cleaner import TextCleaner
    from src.core.utils.language_detector import LanguageDetector
    from src.core.rapport.report_gene import ReportGenerator
    from src.core.rapport.csv_export import CSVExporter

    logger = logging.getLogger(__name__)
    start_time = time.time()
    
    try:
       
        # ÉTAPE 1 : CHARGEMENT DES DONNÉES
        print_step(1, 6, "Chargement des données")
        
        loader = DataLoader(strict_validation=args.strict)
        
        print_info(f"Fichier d'entrée : {args.input}")
        
        try:
            reviews = loader.load(args.input, auto_format=args.auto_format)
            print_success(f"{len(reviews)} reviews chargées avec succès")
        except Exception as e:
            print_error(f"Erreur lors du chargement : {e}")
            logger.error(f"Erreur chargement : {e}", exc_info=True)
            return 1
        
       
        # ÉTAPE 2 : NETTOYAGE DES TEXTES
        print_step(2, 6, "Nettoyage des textes")
        
        cleaner = TextCleaner()
        
        cleaned_count = 0
        for i, review in enumerate(reviews):
            original_text = review['review_text']
            clean_text = cleaner.clean(original_text)
            review['review_text_clean'] = clean_text
            
            if len(original_text) != len(clean_text):
                cleaned_count += 1
            
            # Progress bar
            if not args.quiet:
                print_progress_bar(
                    i + 1,
                    len(reviews),
                    prefix='Nettoyage:',
                    suffix=f'{i + 1}/{len(reviews)}'
                )
        
        print_success(f"{cleaned_count} textes nettoyés")
        
       
        # ÉTAPE 3 : DÉTECTION DE LANGUE
        print_step(3, 6, "Détection de langue")
        
        detector = LanguageDetector()
        language_counts = {}
        
        for i, review in enumerate(reviews):
            lang_result = detector.detect(review['review_text_clean'])
            review['detected_language'] = lang_result['language']
            
            lang = lang_result['language']
            language_counts[lang] = language_counts.get(lang, 0) + 1
            
            if not args.quiet:
                print_progress_bar(
                    i + 1,
                    len(reviews),
                    prefix='Détection:',
                    suffix=f'{i + 1}/{len(reviews)}'
                )
        
        for lang, count in language_counts.items():
            print_info(f"Langue {lang.upper()} : {count} reviews")
        
       
        # ÉTAPE 4 : ANALYSE DE SENTIMENT
        print_step(4, 6, "Analyse de sentiment")
        
        print_info(f"Analyseur : {args.analyzer}")
        print_info(f"Stratégie : {args.strategy if args.analyzer == 'hybrid' else 'N/A'}")
        
        # Crée l'analyseur selon le type
        analyzer = None
        if args.analyzer == 'vader':
            from src.core.analyseur_sentiment.vader_analyzer import VADERAnalyzer
            analyzer = VADERAnalyzer()
        elif args.analyzer == 'transformer':
            from src.core.analyseur_sentiment.transformer_analyzer import TransformerAnalyzer
            analyzer = TransformerAnalyzer()
        else:
            from src.core.analyseur_sentiment.hybrid_analyzer import HybridAnalyzer
            analyzer = HybridAnalyzer(strategy=args.strategy)
        
        print_info(f"Analyseurs disponibles : {', '.join(analyzer.get_available_analyzers()) if hasattr(analyzer, 'get_available_analyzers') else analyzer.get_name()}")
        
        results = []
        errors = 0
        
        for i, review in enumerate(reviews):
            try:
                result = analyzer.analyze(
                    review['review_text_clean'],
                    review['detected_language']
                )
                results.append(result)
            
            except Exception as e:
                logger.error(f"Erreur analyse review #{i + 1} : {e}")
                errors += 1
                # Résultat par défaut en cas d'erreur
                results.append({
                    'sentiment': 'ERREUR',
                    'score': 0,
                    'confidence': 0,
                    'language': review.get('detected_language', 'unknown'),
                    'analyzer': 'error'
                })
            
            if not args.quiet:
                print_progress_bar(
                    i + 1,
                    len(reviews),
                    prefix='Analyse:  ',
                    suffix=f'{i + 1}/{len(reviews)}'
                )
        
        if errors > 0:
            print_warning(f"{errors} erreurs d'analyse (résultats par défaut utilisés)")
        
        print_success(f"{len(results)} reviews analysées")
        
       
        # ÉTAPE 5 : GÉNÉRATION DU RAPPORT
        print_step(5, 6, "Génération du rapport statistique")
        
        report_gen = ReportGenerator()
        summary = report_gen.generate_summary(results)
        
        ## Sauvegarde le rapport
        summary_path = Path(args.output_dir) / 'summary.json'
        report_gen.save_summary(summary, str(summary_path))
        
        file_size = summary_path.stat().st_size / (1024 * 1024)  # MB
        print_file_info(str(summary_path), file_size)
        
        ## Affiche le résumé
        if not args.quiet:
            print_summary_table(summary)
        
       
        # ÉTAPE 6 : EXPORT CSV
        print_step(6, 6, "Export des résultats")
        
        csv_exporter = CSVExporter()
        csv_path = Path(args.output_dir) / 'results.csv'
        csv_exporter.export(reviews, results, str(csv_path))
        
        file_size = csv_path.stat().st_size / (1024 * 1024)  # MB
        print_file_info(str(csv_path), file_size)
        
       
        # RÉCAPITULATIF
        elapsed_time = time.time() - start_time
        
        print(f"\n{Colors.BOLD}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.SUCCESS}{Colors.BOLD}✓ ANALYSE TERMINÉE AVEC SUCCÈS{Colors.RESET}")
        print(f"{Colors.BOLD}{'═' * 70}{Colors.RESET}\n")
        
        print(f"{Colors.INFO} Fichiers générés :{Colors.RESET}")
        print(f"  • {summary_path}")
        print(f"  • {csv_path}")
        print(f"  • logs/sentiment_engine.log")
        
        print(f"\n{Colors.INFO}Temps d'exécution :{Colors.RESET} {elapsed_time:.2f}s")
        print(f"{Colors.INFO} Vitesse moyenne :{Colors.RESET} {len(reviews) / elapsed_time:.1f} reviews/s")
        
        print(f"\n{Colors.BOLD}{'═' * 70}{Colors.RESET}\n")
        
        logger.info("Pipeline terminé avec succès")
        logger.info(f"Temps d'exécution : {elapsed_time:.2f}s")
        
        return 0
    
    except KeyboardInterrupt:
        print_warning("\n\nAnalyse interrompue par l'utilisateur")
        logger.warning("Analyse interrompue par l'utilisateur")
        return 130
    
    except Exception as e:
        print_error(f"\n\nErreur fatale : {e}")
        logger.error(f"Erreur fatale : {e}", exc_info=True)
        return 1



# PARSING DES ARGUMENTS
def parse_arguments():
    """Parse les arguments de la ligne de commande"""
    parser = argparse.ArgumentParser(
        description='Sentiment Analysis Engine - Analyse de sentiment multilingue',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation :
  
  # Analyse basique
  python -m src.cli.main --input data/input/reviews.json
  
  # Avec analyseur spécifique
  python -m src.cli.main --input data/input/reviews.json --analyzer transformer
  
  # Mode silencieux
  python -m src.cli.main --input data/input/reviews.json --quiet
  
  # Avec logs debug
  python -m src.cli.main --input data/input/reviews.json --log-level DEBUG
        """
    )
    
    # Arguments obligatoires
    parser.add_argument(
        '--input',
        '-i',
        type=str,
        default='data/input/',
        help='Chemin du fichier JSON d\'entrée (défaut: data/input/reviews.json)'
    )
    
    # Arguments optionnels
    parser.add_argument(
        '--output-dir',
        '-o',
        type=str,
        default='data/output',
        help='Dossier de sortie (défaut: data/output)'
    )
    
    parser.add_argument(
        '--analyzer',
        '-a',
        type=str,
        choices=['vader', 'transformer', 'hybrid'],
        default='hybrid',
        help='Type d\'analyseur à utiliser (défaut: hybrid)'
    )
    
    parser.add_argument(
        '--strategy',
        '-s',
        type=str,
        choices=['fallback', 'weighted', 'confidence'],
        default='fallback',
        help='Stratégie pour l\'analyseur hybrid (défaut: fallback)'
    )
    
    parser.add_argument(
        '--log-level',
        '-l',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Niveau de logging (défaut: INFO)'
    )
    
    parser.add_argument(
        '--log-file',
        type=str,
        default='logs/sentiment_engine.log',
        help='Fichier de log (défaut: logs/sentiment_engine.log)'
    )
    
    parser.add_argument(
        '--quiet',
        '-q',
        action='store_true',
        help='Mode silencieux (pas de progress bars)'
    )
    
    parser.add_argument(
        '--strict',
        action='store_true',
        help='Mode strict (arrêt sur première erreur de validation)'
    )

    parser.add_argument(
        '--auto-format',
        '-af',
        action='store_true',
        help='Prends n\'importe quel format de json si activé'
    )
    
    parser.add_argument(
        '--version',
        '-v',
        action='version',
        version=f'Sentiment Analysis Engine {get_config("app.version", "1.0.0")}'
    )
    
    return parser.parse_args()



# POINT D'ENTRÉE
def main():
    """Point d'entrée principal"""
    # Parse les arguments
    args = parse_arguments()
    
    # Setup logging
    setup_logging(args.log_level, args.log_file)
    
    # Affiche la bannière
    if not args.quiet:
        print_banner()
    
    # Exécute le pipeline
    exit_code = run_pipeline(args)
    
    # Sortie
    sys.exit(exit_code)


if __name__ == "__main__":
    main()