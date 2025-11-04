"""
Configuration Loader
Charge et valide la configuration depuis settings.yaml
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Exception levée quand la configuration est invalide"""
    pass


class Config:
    """
    Classe Singleton pour gérer la configuration globale
    """
    
    _instance: Optional['Config'] = None
    _config: Dict[str, Any] = {}
    
    def __new__(cls):
        """Pattern Singleton : Une seule instance"""
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialise la configuration si pas encore fait"""
        if not self._config:
            self.load()
    
    def load(self, config_path: Optional[str] = None) -> None:
        """
        Charge la configuration depuis le fichier YAML
        
        Argument:
            config_path: Chemin vers le fichier de config (optionnel)
        
        Erreur:
            ConfigurationError: Si le fichier n'existe pas ou est invalide
        """
        if config_path is None:
            # Trouve le chemin du fichier config automatiquement
            current_dir = Path(__file__).parent
            config_path = current_dir / "settings.yaml"
        else:
            config_path = Path(config_path)
        
        # Vérifie que le fichier existe
        if not config_path.exists():
            raise ConfigurationError(
                f"Fichier de configuration introuvable : {config_path}"
            )
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
            
            logger.info(f"Configuration chargée depuis {config_path}")
            
            # Valide la configuration
            self._validate()
            
        except yaml.YAMLError as e:
            raise ConfigurationError(
                f"Erreur de parsing YAML : {e}"
            )
        except Exception as e:
            raise ConfigurationError(
                f"Erreur lors du chargement de la configuration : {e}"
            )
    
    def _validate(self) -> None:
       
        required_keys = [
            'sentiment',
            'transformers',
            'data',
            'output',
            'logging'
        ]
        
        for key in required_keys:
            if key not in self._config:
                raise ConfigurationError(
                    f"Clé obligatoire manquante dans la configuration : {key}"
                )
        
        logger.debug("Configuration validée avec succès")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Récupère une valeur de configuration par son chemin
        """
        keys = key_path.split('.')
        value = self._config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            if default is not None:
                return default
            raise ConfigurationError(
                f"Clé de configuration introuvable : {key_path}"
            )
    
    def set(self, key_path: str, value: Any) -> None:
        """
        Modifie une valeur de configuration (mais pas nécessaire)
        """
        keys = key_path.split('.')
        config = self._config
        
        # Navigue jusqu'à l'avant-dernière clé
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Modifie la dernière clé
        config[keys[-1]] = value
        logger.debug(f"Configuration modifiée : {key_path} = {value}")
    
    @property
    def all(self) -> Dict[str, Any]:
        """Retourne toute la configuration"""
        return self._config.copy()
    
    def __repr__(self) -> str:
        return f"Config(loaded={bool(self._config)})"


# Instance globale (Singleton)
config = Config()


# Fonctions utilitaires pour accès rapide
def get_config(key_path: str, default: Any = None) -> Any:
    """Raccourci pour accéder à la configuration"""
    return config.get(key_path, default)
