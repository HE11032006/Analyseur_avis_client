"""
Test manuel du DataLoader
=========================

Script pour tester le DataLoader de manière interactive
"""

import logging
from src.core.data_nettoyage.loader import DataLoader
from src.config.settings import Config

# Configure le logging pour voir les détails
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    print("=" * 60)
    print("TEST MANUEL DU DATALOADER")
    print("=" * 60)
    
    # Crée le loader
    loader = DataLoader(strict_validation=False)
    print(f"\nDataLoader créé : {loader}")
    
    # Teste avec le fichier de test
    filepath = ('tests/fxt/reviews.json')
    
    print(f"\n Chargement du fichier : {filepath}")
    print("-" * 60)
    
    # Infos sur le fichier
    info = loader.get_file_info(filepath)
    print("\nInformations fichier :")
    print(f"  - Existe : {info['exists']}")
    print(f"  - Taille : {info['size_readable']}")
    print(f"  - Lisible : {info['is_readable']}")
    
    # Charge le fichier
    try:
        reviews = loader.load(filepath)
        
        print(f"\nChargement réussi : {len(reviews)} reviews valides")
        print("-" * 60)
        
        # Affiche les reviews
        print("\n Reviews chargées :")
        for i, review in enumerate(reviews, 1):
            print(f"\n{i}. Review ID: {review['review_id']}")
            print(f"   Texte : {review['review_text'][:80]}...")
            print(f"   Champs : {list(review.keys())}")
            
            # Metadata de validation
            if '_validated' in review:
                print(f" Validé (longueur texte: {review.get('_text_length')})")
        
        print("\n" + "=" * 60)
        print("TEST RÉUSSI")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n ERREUR : {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()