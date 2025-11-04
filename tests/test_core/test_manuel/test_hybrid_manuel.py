"""
Test manuel du HybridAnalyzer
==============================
"""

import logging
from src.core.analyseur_sentiment.hybrid_analyzer import HybridAnalyzer

logging.basicConfig(level=logging.INFO)

def test_strategy(strategy_name):
    """Teste une stratégie"""
    print(f"\n{'='*60}")
    print(f"STRATÉGIE : {strategy_name.upper()}")
    print(f"{'='*60}")
    
    analyzer = HybridAnalyzer(strategy=strategy_name)
    print(f"✓ Analyzer créé : {analyzer}")
    print(f"  Analyseurs disponibles : {analyzer.get_available_analyzers()}")
    
    texts = [
        ("Excellent produit! Je recommande.", "fr", "POSITIF"),
        ("Terrible quality. Very disappointed.", "en", "NÉGATIF"),
        ("Produit correct, rien d'exceptionnel.", "fr", "NEUTRE"),
    ]
    
    for text, lang, expected in texts:
        result = analyzer.analyze(text, lang)
        
        print(f"\n Texte : {text[:50]}...")
        print(f"   Langue : {lang}")
        print(f"   → Sentiment : {result['sentiment']} (attendu: {expected})")
        print(f"   → Score : {result['score']:.3f}")
        print(f"   → Confiance : {result['confidence']:.2%}")
        print(f"   → Analyseurs : {', '.join(result['analyzers_used'])}")
        
        if 'individual_results' in result:
            print(f"   → Détails combinaison :")
            for name, res in result['individual_results'].items():
                print(f"      • {name}: {res['sentiment']} ({res['score']:.3f})")

def main():
    print("="*60)
    print("TEST MANUEL HYBRID ANALYZER")
    print("="*60)
    
    # Test les 3 stratégies
    for strategy in ['fallback', 'weighted', 'confidence']:
        try:
            test_strategy(strategy)
        except Exception as e:
            print(f"\n Erreur avec stratégie {strategy}: {e}")
    
    print("\n" + "="*60)
    print(" TESTS TERMINÉS")
    print("="*60)

if __name__ == "__main__":
    main()
