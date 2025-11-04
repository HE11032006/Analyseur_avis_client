"""
Review Validator Module
=======================

Valide la structure et le contenu des avis clients.
"""

import logging
from typing import Dict, List, Any, Optional

from src.config.settings import get_config

logger = logging.getLogger(__name__)



# EXCEPTIONS CUSTOM


class ValidationError(Exception):
    """Exception levée quand la validation échoue"""
    pass


class MissingFieldError(ValidationError):
    """Exception pour champ obligatoire manquant"""
    pass


class InvalidDataError(ValidationError):
    """Exception pour données invalides"""
    pass


# 
# CLASSE PRINCIPALE


class ReviewValidator:
   
    
    def __init__(self):
       
        self.required_fields = get_config(
            "data.validation.required_fields",
            ["review_id", "review_text"]
        )
        self.min_text_length = get_config("data.validation.min_text_length", 3)
        self.max_text_length = get_config("data.validation.max_text_length", 5000)
        
        logger.info(
            f"ReviewValidator initialisé - "
            f"Champs requis: {self.required_fields}"
        )
    
    def validate_batch(
        self,
        reviews: List[Dict[str, Any]],
        strict: bool = False
    ) -> List[Dict[str, Any]]:
       
        # ÉTAPE 1 : VALIDATION STRUCTURE GLOBALE
        # Vérifie que c'est bien une liste
        if not isinstance(reviews, list):
            raise ValidationError(
                f"Les reviews doivent être une liste, reçu : {type(reviews)}"
            )
        
        if len(reviews) == 0:
            logger.warning("Liste de reviews vide")
            return []
        
        logger.info(f"Validation de {len(reviews)} reviews...")
        

        # ÉTAPE 2 : VALIDATION INDIVIDUELLE
        valid_reviews = []
        errors_count = 0
        
        for idx, review in enumerate(reviews):
            try:
                # Valide et nettoie la review
                is_valid, clean_review, error_msg = self.validate(review)
                
                if is_valid:
                    valid_reviews.append(clean_review)
                else:
                    errors_count += 1
                    logger.warning(
                        f"Review #{idx + 1} invalide : {error_msg}"
                    )
                    
                    if strict:
                        raise InvalidDataError(
                            f"Review #{idx + 1} invalide : {error_msg}"
                        )
            
            except Exception as e:
                errors_count += 1
                logger.error(f"Erreur validation review #{idx + 1} : {e}")
                
                if strict:
                    raise
        
        
        # ÉTAPE 3 : RAPPORT FINAL
        logger.info(
            f"Validation terminée : {len(valid_reviews)} valides, "
            f"{errors_count} erreurs"
        )
        
        if len(valid_reviews) == 0:
            raise ValidationError("Aucune review valide trouvée")
        
        return valid_reviews
    
    def validate(
        self,
        review: Dict[str, Any]
    ) -> tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        
       
        # VALIDATION 1 : TYPE
        if not isinstance(review, dict):
            return False, None, f"Review doit être un dict, reçu : {type(review)}"
        
       
        # VALIDATION 2 : CHAMPS REQUIS
        for field in self.required_fields:
            if field not in review:
                return False, None, f"Champ obligatoire manquant : {field}"
        
        # VALIDATION 3 : REVIEW_TEXT NON VIDE
        review_text = review.get('review_text')
        
        # Vérifie que review_text n'est pas None ou vide
        if not review_text or not isinstance(review_text, str):
            return False, None, "review_text est vide ou invalide"
        
        # Nettoie les espaces
        review_text = review_text.strip()
        
        if len(review_text) == 0:
            return False, None, "review_text est vide après nettoyage"
        
        # 
        # VALIDATION 4 : LONGUEUR DU TEXTE
        # 
        
        text_length = len(review_text)
        
        if text_length < self.min_text_length:
            return False, None, (
                f"review_text trop court : {text_length} caractères "
                f"(min: {self.min_text_length})"
            )
        
        if text_length > self.max_text_length:
            logger.warning(
                f"review_text très long ({text_length} caractères), "
                f"sera tronqué à {self.max_text_length}"
            )
            review_text = review_text[:self.max_text_length]
        
       
        # ÉTAPE 5 : SANITIZATION (NETTOYAGE)
        
        
        clean_review = self._sanitize(review, review_text)
        
        return True, clean_review, None
    
    def _sanitize(
        self,
        review: Dict[str, Any],
        clean_text: str
    ) -> Dict[str, Any]:
        """
        Nettoie et standardise une review
        
        Opérations :
        - Copie la review (évite modification originale)
        - Remplace review_text par version nettoyée
        - Convertit review_id en string si nécessaire
        - Supprime les clés avec valeurs None
        - Ajoute metadata de validation
        
        Args:
            review (Dict) : Review originale
            clean_text (str) : Texte déjà nettoyé
        
        Returns:
            Dict : Review nettoyée
        
        POURQUOI cette méthode ?
        - Centralise toute la logique de nettoyage
        - Garantit un format uniforme
        - Facilite les modifications futures
        """
        
        # Copie pour ne pas modifier l'original
        # POURQUOI .copy() ?
        # review_original = review
        # review_original['text'] = "modifié"  ← modifie aussi l'original !
        clean_review = review.copy()
        
        # Remplace le texte par la version nettoyée
        clean_review['review_text'] = clean_text
        
        # Standardise review_id en string
        # POURQUOI ?
        # - Peut être int, float, string dans le JSON
        # - Uniformiser facilite les traitements futurs
        if 'review_id' in clean_review:
            clean_review['review_id'] = str(clean_review['review_id'])
        
        # Supprime les clés avec valeurs None ou vides
        # POURQUOI ?
        # - Évite les valeurs inutiles dans les exports
        # - Simplifie le traitement
        clean_review = {
            k: v for k, v in clean_review.items()
            if v is not None and v != ''
        }
        
        # Ajoute metadata de validation (optionnel mais utile)
        clean_review['_validated'] = True
        clean_review['_text_length'] = len(clean_text)
        
        return clean_review
    
    def has_required_fields(self, review: Dict[str, Any]) -> bool:
        """
        Vérifie rapidement si une review a tous les champs requis
        
        Méthode helper pour check rapide sans validation complète
        
        Args:
            review (Dict) : Review à vérifier
        
        Returns:
            bool : True si tous les champs requis présents
        
        Example:
            >>> validator.has_required_fields({'review_id': '1'})
            False  # Manque review_text
        """
        return all(field in review for field in self.required_fields)
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return (
            f"ReviewValidator("
            f"required={self.required_fields}, "
            f"min_length={self.min_text_length}, "
            f"max_length={self.max_text_length}"
            f")"
        )