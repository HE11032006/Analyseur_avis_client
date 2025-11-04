"""
Test manuel du TextCleaner
===========================

Script pour tester le TextCleaner de manière interactive
"""

import logging
from src.core.data_nettoyage.cleaner import TextCleaner

# Configure le logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def print_comparison(label, original, cleaned):
    """Affiche une comparaison avant/après"""
    print(f"\n{'='*60}")
    print(f"{label}")
    print(f"{'='*60}")
    print(f"📥 AVANT ({len(original)} car.) :")
    print(f"   {repr(original)}")
    print(f"\n📤 APRÈS ({len(cleaned)} car.) :")
    print(f"   {repr(cleaned)}")
    print(f"\n📊 Différence : {len(original) - len(cleaned)} caractères supprimés")

def main():
    print("=" * 60)
    print("TEST MANUEL DU TEXT CLEANER")
    print("=" * 60)
    
    # Crée le cleaner
    cleaner = TextCleaner()
    print(f"\n✓ TextCleaner créé : {cleaner}")
    
    # Tests de cas réels
    test_cases = [
        {
            'label': 'Test 1 : URLs et espaces',
            'text': "  Super produit!  Visitez http://spam.com pour plus d'infos  "
        },
        {
            'label': 'Test 2 : Emojis et ponctuation (à préserver)',
            'text': "Excellent!!! 😀😀😀 J'adore ce produit! ⭐⭐⭐⭐⭐"
        },
        {
            'label': 'Test 3 : Email et caractères spéciaux',
            'text': "Contact: spam@example.com - Prix: 29.99€ - Note: 5/5"
        },
        {
            'label': 'Test 4 : Avis complet réaliste',
            'text': """
            Excellent produit!!! Je suis très satisfait 😀
            Livraison rapide, emballage soigné.
            Rapport qualité/prix imbattable: 29.99€
            Je recommande vivement! ⭐⭐⭐⭐⭐
            Plus d'infos sur http://example.com ou contactez support@shop.com
            """
        },
        {
            'label': 'Test 5 : Avis négatif',
            'text': """
            Très déçu!!! 😞 Qualité médiocre.
            Service client ne répond pas: complaint@scam.com
            À éviter absolument!!! Site: http://scam.com
            """
        },
        {
            'label': 'Test 6 : Multiligne et espaces anarchiques',
            'text': "Super    produit\n\n\nGénial    avec    beaucoup    d'espaces"
        },
        {
            'label': 'Test 7 : Accents et caractères français',
            'text': "Très élégant! Qualité irréprochable. C'est génial, j'adore!"
        }
    ]
    
    # Exécute les tests
    for test in test_cases:
        original = test['text']
        cleaned = cleaner.clean(original)
        print_comparison(test['label'], original, cleaned)
        
        # Statistiques
        stats = cleaner.get_cleaning_stats(original)
        print(f"\n📈 Statistiques :")
        print(f"   URLs trouvées : {stats['urls_found']}")
        print(f"   Emails trouvés : {stats['emails_found']}")
        print(f"   Espaces supprimés : {stats['extra_spaces_removed']}")
    
    print("\n" + "=" * 60)
    print("✅ TESTS TERMINÉS")
    print("=" * 60)

if __name__ == "__main__":
    main()