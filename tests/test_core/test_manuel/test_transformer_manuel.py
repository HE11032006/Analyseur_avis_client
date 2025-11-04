"""
Test manuel du TransformerAnalyzer
===================================
"""

import logging
from src.core.analyseur_sentiment.transformer_analyzer import TransformerAnalyzer

logging.basicConfig(level=logging.INFO)

def main():
    print("="*60)
    print("TEST MANUEL TRANSFORMER ANALYZER")
    print("="*60)
    
    analyzer = TransformerAnalyzer()
    print(f"\n✓ Analyzer créé : {analyzer}\n")
    
    # Tests français
    print("🇫🇷 TESTS FRANÇAIS")
    print("-"*60)
    
    texts_fr = [
        "Excellent produit! Je recommande vivement.",
        "Très déçu. Qualité médiocre.",
        "Produit correct, rien d'exceptionnel."
    ]
    
    for text in texts_fr:
        result = analyzer.analyze(text, "fr")
        print(f"\n📝 Texte : {text}")
        print(f"   → Sentiment : {result['sentiment']}")
        print(f"   → Score : {result['score']:.3f}")
        print(f"   → Confiance : {result['confidence']:.2%}")
        print(f"   → Temps : {result['inference_time_ms']:.1f}ms")
    
    # Tests anglais
    print("\n\n🇬🇧 TESTS ANGLAIS")
    print("-"*60)
    
    texts_en = [
        "Amazing product! Highly recommended.",
        "Terrible quality. Very disappointed.",
        "It's okay, nothing special."
    ]
    
    for text in texts_en:
        result = analyzer.analyze(text, "en")
        print(f"\n📝 Texte : {text}")
        print(f"   → Sentiment : {result['sentiment']}")
        print(f"   → Score : {result['score']:.3f}")
        print(f"   → Confiance : {result['confidence']:.2%}")
    
    # Test batch
    print("\n\n📦 TEST BATCH")
    print("-"*60)
    
    batch_texts = [
        "Super!",
        "Nul!",
        "Moyen.",
        "Génial!",
        "Horrible."
    ]
    
    results = analyzer.analyze_batch(batch_texts, "fr")
    print(f"\n✓ {len(results)} textes analysés")
    for text, result in zip(batch_texts, results):
        print(f"   {text:15} → {result['sentiment']:10} ({result['score']:+.2f})")
    
    print("\n" + "="*60)
    print("✅ TESTS TERMINÉS")
    print("="*60)

if __name__ == "__main__":
    main()