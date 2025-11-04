"""
Data Loader Module
******************

Charge les fichiers JSON de reviews avec gestion robuste des erreurs.
"""

import json
import logging
import os
from pathlib import Path
from typing import List, Dict, Any, Optional

from src.config.settings import get_config
from src.core.data_nettoyage.validation import ReviewValidator, ValidationError

logger = logging.getLogger(__name__)



# EXCEPTIONS CUSTOM
class DataLoadError(Exception):
    """Exception de base pour erreurs de chargement"""
    pass


class FileNotFoundError(DataLoadError):
    """Fichier introuvable"""
    pass


class EncodingError(DataLoadError):
    """Erreur d'encodage"""
    pass


class JSONParseError(DataLoadError):
    """Erreur de parsing JSON"""
    pass


# CLASSE PRINCIPALE

class DataLoader:
    """
    Chargeur de fichiers JSON avec gestion robuste des erreurs
    """
    
    def __init__(
        self,
        validator: Optional[ReviewValidator] = None,
        strict_validation: bool = False
    ):
        self.validator = validator or ReviewValidator()
        self.strict_validation = strict_validation
        
        # Liste des encodages à tenter (ordre d'importance)
        # POURQUOI cet ordre ?
        # 1. UTF-8 : Standard moderne, 90% des cas
        # 2. Latin-1 : Europe, compatible ASCII
        self.encodings = get_config(
            "data.input.fallback_encodings",
            ["utf-8", "latin-1"]
        )
        
        logger.info(
            f"DataLoader initialisé - "
            f"Encodages supportés: {self.encodings}, "
            f"Validation stricte: {self.strict_validation}"
        )
    
    def load(self, filepath: str, auto_format: bool = False) -> List[Dict[str, Any]]:
        """
        Charge un fichier JSON de reviews

        """
        
        logger.info(f"Chargement du fichier : {filepath}")
        
        
        # ÉTAPE 1 : VALIDATION DU CHEMIN
        # - Méthodes utiles (.exists(), .is_file(), etc.)
        filepath = Path(filepath)
        
        # Vérifie existence
        if not filepath.exists():
            error_msg = f"Fichier introuvable : {filepath}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        # Vérifie que c'est bien un fichier (pas un dossier)
        if not filepath.is_file():
            error_msg = f"Le chemin n'est pas un fichier : {filepath}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        logger.debug(f"Fichier trouvé : {filepath.absolute()}")
        
        
        # ÉTAPE 2 : LECTURE AVEC FALLBACK ENCODAGE
        file_content = self._read_file_with_fallback(filepath)
        
        
        # ÉTAPE 3 : PARSING JSON
        data = self._parse_json(file_content, filepath)
        
        
        # ÉTAPE 4 : VALIDATION STRUCTURE
        if auto_format:
            logger.info("Mode auto-format activé : détection automatique de la structure JSON...")

            # Cas 1 : JSON déjà au bon format
            if isinstance(data, list):
                reviews = data

            # Cas 2 : JSON avec une clé connue (reviews, data, items, etc.)
            elif isinstance(data, dict):
                possible_keys = ["reviews", "data", "items", "results", "entries"]
                for key in possible_keys:
                    if key in data:
                        reviews = data[key]
                        logger.info(f"Clé '{key}' détectée automatiquement.")
                        break
                else:
                    # Cas 3 : un seul objet dict représentant une review
                    reviews = [data]

            # Cas 4 : Format totalement inconnu
            else:
                raise ValidationError(f"Format JSON non reconnu ({type(data)}) en mode auto-format.")

            # --- Normalisation minimale ---
            normalized = []
            for idx, r in enumerate(reviews):
                if not isinstance(r, dict):
                    logger.warning(f"Review #{idx+1} ignorée : structure invalide ({type(r)})")
                    continue

                review_text = (
                    r.get("review_text")
                    or r.get("text")
                    or r.get("comment")
                    or r.get("message")
                    or r.get("content")
                    or r.get("body")
                    or r.get("avis")
                    or r.get("review")
                )

                # Vérification texte
                if not review_text or len(str(review_text).strip()) < 3:
                    logger.warning(f"Review #{idx+1} ignorée : texte vide, trop court ou invalide.")
                    continue

                review_id = (
                    r.get("review_id")
                    or r.get("id")
                    or r.get("uid")
                )

                normalized.append({
                    "review_id": str(review_id),
                    "review_text": str(review_text).strip()
                })

            data = normalized

        else:
            # Mode strict : on s'attend à une liste ou à une clé 'reviews'
            if not isinstance(data, list):
                if isinstance(data, dict) and 'reviews' in data:
                    logger.warning("JSON contient un objet avec clé 'reviews', extraction automatique.")
                    data = data['reviews']
                else:
                    raise ValidationError(
                        f"Le JSON doit contenir une liste de reviews, reçu : {type(data)}"
                    )

        logger.info(f"Structure JSON valide : {len(data)} reviews trouvées")

        # ÉTAPE 5 : VALIDATION DES REVIEWS
        valid_reviews = self.validator.validate_batch(
            data,
            strict=self.strict_validation
        )

        logger.info(
            f"Chargement terminé avec succès : "
            f"{len(valid_reviews)}/{len(data)} reviews valides"
        )

        return valid_reviews
    
    def _read_file_with_fallback(self, filepath: Path) -> str:
        """
        Lit un fichier en essayant plusieurs encodages
        """
        
        # Essaie chaque encodage
        for encoding in self.encodings:
            try:
                logger.debug(f"Tentative de lecture avec encodage : {encoding}")
                
                # - On passe au prochain encodage
                with open(filepath, 'r', encoding=encoding, errors='strict') as f:
                    content = f.read()
                
                # Si on arrive ici, lecture réussie !
                logger.info(f"Fichier lu avec succès (encodage : {encoding})")
                return content
            
            except UnicodeDecodeError as e:
                # Encodage incorrect, on essaie le suivant
                logger.debug(
                    f"Échec encodage {encoding} : {e} - "
                    f"Tentative encodage suivant..."
                )
                continue
            
            except Exception as e:
                # Autre erreur (permissions, etc.)
                logger.error(f"Erreur inattendue lors de la lecture : {e}")
                raise DataLoadError(f"Erreur de lecture du fichier : {e}")
        
        # Si on arrive ici, aucun encodage n'a marché
        error_msg = (
            f"Impossible de lire le fichier avec les encodages : "
            f"{', '.join(self.encodings)}"
        )
        logger.error(error_msg)
        raise EncodingError(error_msg)
    
    def _parse_json(self, content: str, filepath: Path) -> Any:
        """
        Parse une chaîne JSON avec gestion d'erreurs
        """
        
        try:
            logger.debug("Parsing JSON...")
            data = json.loads(content)
            logger.debug(f"JSON parsé avec succès : type = {type(data)}")
            return data
        
        except json.JSONDecodeError as e:
            # JSON malformé (virgule en trop, guillemet manquant, etc.)
            error_msg = (
                f"JSON malformé dans {filepath} : "
                f"Ligne {e.lineno}, Colonne {e.colno} - {e.msg}"
            )
            logger.error(error_msg)
            
            # Log un extrait du contenu problématique
            if e.pos is not None:
                start = max(0, e.pos - 50)
                end = min(len(content), e.pos + 50)
                excerpt = content[start:end]
                logger.error(f"Extrait problématique : ...{excerpt}...")
            
            raise JSONParseError(error_msg)
        
        except Exception as e:
            # Autre erreur inattendue
            error_msg = f"Erreur inattendue lors du parsing JSON : {e}"
            logger.error(error_msg)
            raise JSONParseError(error_msg)
    
    
    def get_file_info(self, filepath: str) -> Dict[str, Any]:
        """
        Récu^érer des informations d'un fichier sans le charger
        """
        
        filepath = Path(filepath)
        
        info = {
            'path': str(filepath.absolute()),
            'exists': filepath.exists(),
            'is_file': filepath.is_file() if filepath.exists() else False,
            'size_bytes': None,
            'size_readable': None,
            'is_readable': False
        }
        
        if filepath.exists() and filepath.is_file():
            try:
                # Taille en bytes
                size = filepath.stat().st_size
                info['size_bytes'] = size
                
                # Taille lisible (KB, MB, GB)
                info['size_readable'] = self._format_size(size)
                
                # Test de lecture (premier byte)
                with open(filepath, 'r', encoding='utf-8') as f:
                    f.read(1)
                info['is_readable'] = True
            
            except Exception as e:
                logger.warning(f"Impossible de lire les infos du fichier : {e}")
                info['is_readable'] = False
        
        return info
    
    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """
        Convertit bytes en format lisible pour la récupération des tailles des fichiers
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    
    def __repr__(self) -> str:
        """Représentation string pour debugging"""
        return (
            f"DataLoader("
            f"encodings={self.encodings}, "
            f"strict={self.strict_validation}"
            f")"
        )