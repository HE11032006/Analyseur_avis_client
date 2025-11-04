"""
Test manuel complet du système de reporting
============================================
"""

import logging
from src.core.data_nettoyage.loader import DataLoader
from src.core.data_nettoyage.cleaner import TextCleaner
from src.core.utils.language_detector import LanguageDetector
from src.core.analyseur_sentiment.hybrid_analyzer import HybridAnalyzer
from src.core.rapport.report_gene import ReportGenerator
from src.core.rapport.csv_export import CSVExporter

logging.basicConfig(level=logging.INFO)

def main():
    print("="*70)
    print("TEST MANUEL COMPLET - PIPELINE D'ANALYSE + REPORTING")
    print("="*70)
    
    
    # ÉTAPE 1 : CHARGEMENT DES DONNÉES
    
    
    print("\n ÉTAPE 1 : Chargement des données")
    print("-"*70)
    
    loader = DataLoader()
    reviews = loader.load('data/input/reviews.json')
    print(f"✓ {len(reviews)} reviews chargées")
    
    
    # ÉTAPE 2 : NETTOYAGE DES TEXTES
    
    
    print("\n ÉTAPE 2 : Nettoyage des textes")
    print("-"*70)
    
    cleaner = TextCleaner()
    for review in reviews:
        original_text = review['review_text']
        clean_text = cleaner.clean(original_text)
        review['review_text_clean'] = clean_text
        
        if len(original_text) != len(clean_text):
            print(f"  Nettoyé : {len(original_text)} → {len(clean_text)} caractères")
    
    print(f"✓ {len(reviews)} textes nettoyés")
    
    
    # ÉTAPE 3 : DÉTECTION DE LANGUE
    
    
    print("\n ÉTAPE 3 : Détection de langue")
    print("-"*70)
    
    detector = LanguageDetector()
    language_counts = {}
    
    for review in reviews:
        lang_result = detector.detect(review['review_text_clean'])
        review['detected_language'] = lang_result['language']
        
        lang = lang_result['language']
        language_counts[lang] = language_counts.get(lang, 0) + 1
    
    for lang, count in language_counts.items():
        print(f"  {lang.upper()}: {count} reviews")
    
    
    # ÉTAPE 4 : ANALYSE DE SENTIMENT
    
    
    print("\nÉTAPE 4 : Analyse de sentiment")
    print("-"*70)
    
    analyzer = HybridAnalyzer(strategy="fallback")
    print(f"✓ Analyzer créé : {analyzer}")
    print(f"  Analyseurs disponibles : {analyzer.get_available_analyzers()}")
    
    results = []
    
    print("\nAnalyse en cours...")
    for i, review in enumerate(reviews, 1):
        try:
            result = analyzer.analyze(
                review['review_text_clean'],
                review['detected_language']
            )
            results.append(result)
            
            if i <= 5:  # Affiche les 5 premiers
                print(f"\n  Review #{i} ({review['detected_language']}):")
                print(f"    Texte : {review['review_text_clean'][:60]}...")
                print(f"    → Sentiment : {result['sentiment']}")
                print(f"    → Score : {result['score']:.3f}")
                print(f"    → Confiance : {result['confidence']:.2%}")
        
        except Exception as e:
            print(f"\n   Erreur review #{i} : {e}")
            results.append({
                'sentiment': 'ERREUR',
                'score': 0,
                'confidence': 0,
                'language': review['detected_language'],
                'analyzer': 'error'
            })
    
    print(f"\n✓ {len(results)} reviews analysées")
    
    
    # ÉTAPE 5 : GÉNÉRATION DU RAPPORT
    
    
    print("\n ÉTAPE 5 : Génération du rapport statistique")
    print("-"*70)
    
    report_gen = ReportGenerator()
    summary = report_gen.generate_summary(results)
    
    print("\nSTATISTIQUES GLOBALES :")
    print(f"  Total reviews : {summary['metadata']['total_reviews']}")
    
    dist = summary['sentiment_distribution']
    print(f"\n  Distribution :")
    print(f"    • Positifs : {dist['positive']['count']} ({dist['positive']['percentage']}%)")
    print(f"    • Négatifs : {dist['negative']['count']} ({dist['negative']['percentage']}%)")
    print(f"    • Neutres  : {dist['neutral']['count']} ({dist['neutral']['percentage']}%)")
    
    scores = summary['average_scores']
    print(f"\n  Scores moyens :")
    print(f"    • Global : {scores['overall']:.4f}")
    print(f"    • Positifs : {scores['positive_avg']:.4f}")
    print(f"    • Négatifs : {scores['negative_avg']:.4f}")
    
    print(f"\n  Confiance moyenne : {summary['average_confidence']:.2%}")
    
    # Sauvegarde le rapport
    report_gen.save_summary(summary, 'data/output/summary.json')
    print("\n✓ Rapport sauvegardé : data/output/summary.json")
    
    
    # ÉTAPE 6 : EXPORT CSV
    
    
    print("\n ÉTAPE 6 : Export CSV")
    print("-"*70)
    
    csv_exporter = CSVExporter()
    csv_exporter.export(reviews, results, 'data/output/results.csv')
    
    print("✓ CSV exporté : data/output/results.csv")
    
    
    # RÉCAPITULATIF
    
    
    print("\n" + "="*70)
    print(" PIPELINE COMPLET TERMINÉ AVEC SUCCÈS")
    print("="*70)
    
    print("\n Fichiers générés :")
    print("  • data/output/summary.json   - Rapport statistique")
    print("  • data/output/results.csv    - Résultats détaillés avec sentiment_final")
    print("  • logs/sentiment_engine.log  - Logs d'exécution")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()