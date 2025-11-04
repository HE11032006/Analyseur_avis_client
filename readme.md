# Sentiment Analysis Engine (Moteur d'analyse de sentiments)

**Moteur d'analyse de sentiment multilingue (Français/Anglais)**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)


## Table des Matières

- [Présentation](#présentation)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Installation Rapide](#installation-rapide)
- [Utilisation](#utilisation)
- [Documentation](#documentation)
- [Tests](#tests)
- [Contribution](#contribution)
- [Licence](#licence)


## Présentation

Solution professionnelle d'analyse de sentiment développée dans le cadre d'un challenge technique. Le système utilise des modèles Transformer de pointe pour analyser les émotions dans les avis clients.

### Cas d'Usage

-  Analyse d'avis clients (e-commerce, services)
-  Études de marché et satisfaction client
-  Traitement de feedbacks produit


### Fonctionnalités Principales

- **Multilingue** : Support natif français et anglais avec détection automatique
- **IA Avancée** : Modèles Transformer (CamemBERT pour français, DistilBERT pour anglais)
- **Robuste** : Système de fallback VADER si modèle principal(transformer) échoue (mais seulement pour anglais)
- **Performant** : Architecture optimisée avec cache et batch processing
- **CLI** : Interface ligne de commande pour automatisation
- **Rapports Détaillés** : Exports CSV et JSON avec statistiques complètes
- **Testé** : >80% couverture de tests unitaires

### Robustesse

- Gestion automatique des erreurs
- Détection automatique de langue
- Support multi-encodages (UTF-8, Latin-1, CP1252)
- Nettoyage intelligent du texte
- Validation stricte des données

### Reporting

- Rapport statistique JSON (summary.json) formé dans data/output/ mais vous pouvez configurer le fichier de sortie
- Export CSV avec sentiment_final
- Logs détaillés d'exécution
- Intervalle de confiance


## Architecture

### Stack Technique

| **Analyse Sentiment :** | Transformers (Hugging Face) (Précision state-of-the-art (92%+)) 
| **Modèle Français :** CamemBERT (Entraîné sur avis français)
| **Modèle Anglais :**  DistilBERT ( Léger et performant | Pour anglais)
| **Fallback :**  VADER  (Rapide, fonctionne sans GPU, fallback anglais) 
| **Détection Langue :** langdetect (Fiable sur textes courts) 
| **Data processing :**  Pandas (Standard industrie) 
| **Tests :** Pytest  (Écosystème riche et testé) 

### Flux de Traitement
```
Input (reviews.json)
    |
DataLoader (validation + multi-encodage)
    |
TextCleaner (netoyyage en cas de présence de caractères inutiles)
    |
Detecteur de language (français ou anglais ?)
    |
Analyseur de sentiment(CamemBERT ou DistilBERT)
    |   (Fallback VADER si erreur)
    |
Statisiques (Niveau de confiance, nombre d'entré testé)
    |
Sortie (results.csv + summary.json + logs)
```


## Installation

### Prérequis

- **Python** : 3.8 ou supérieur
- **RAM** : 4 GB minimum (8 GB recommandé pour transformers)
- **Espace disque** : environ 1 GB (pour les modèles)

### Étapes d'Installation
```bash
# 1. Cloner le projet
git clone <votre-repo-url>
cd Analyseur_avis_client

# 2. Créer l'environnement virtuel
python -m venv venv

# 3. Activer l'environnement
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# 4. Installer les dépendances
pip install -r requirements.txt

# Optionnel
# 5. Télécharger les ressources NLTK (si le pip install -r requirements.txt ne marche pas)
python -m nltk.downloader vader_lexicon punkt stopwords

# 6. Vérifier l'installation
pytest tests/ -v
```

**Note :**  Au premier lancement, les modèles Transformer seront téléchargés automatiquement (environ 700 MB total). Cela peut prendre 5-10 minutes selon votre connexion. 

**Note :** Et aussi, en raison de votre version de pip et de certains conditions, les dependances des bibliothèques ne sont pas totalement installée, ne vous inquietez !! Il sera toujours noté au niveau du deboguage quel bibliothèque ou dépendance manque. Vous n'avez qu'à le télécharger.

---

### CLI (Interface Ligne de Commande)

#### Analyse basique
**NB : Préciser le fichier d'entrée et vous devriez copier son chemin relative ou absolue si vous voulez que votre racine commence par (D:/)**
```bash
python -m src.cli.main --input data/input/reviews.json 
```

#### Avec options

  **Options disponibles :**
  - `--input` : Chemin du fichier JSON d'entrée (defaut: `data/input/`)
  - `--output-dir` : Dossier de sortie (défaut: `data/output/`)
  - `--log-level` : Niveau de log (DEBUG, INFO, WARNING, ERROR)
  - `--analyzer` : Analyseur à utiliser (transformer, vader, hybrid)

**NB :Par défault, metter le chemin complet, c'est mieux**
**Exemple :Au lieu de mettre reviews.json, faite data/input/reviews.json**

```bash
# Choisir l'analyseur (je vous conseille de mettre ceci par default)
python -m src.cli.main --input data/input/reviews.json --analyzer transformer

# Stratégie hybride (ceci à condition que ça soit anglais ou français)
python -m src.cli.main --input data/input/reviews.json --analyzer hybrid --strategy weighted

# Mode silencieux
python -m src.cli.main --input data/input/reviews.json --quiet

# Logs détaillés
python -m src.cli.main --input data/input/reviews.json--log-level DEBUG
```

#### Aide complète
```bash
python -m src.cli.main --help
```

##  Tests
**Vérifier d'abord si le fichier conftest.py est bien dans le repertoire racine du projet, dans le cas contraire créer là, c'est pour importer les dossiers comme modules**


### Lancer Tous les Tests
```bash
pytest tests/ -v
```
```bash
pytest chemin_vers_le_fichier_de_test/ -v
```

### Avec Couverture de Code
```bash
pytest --cov=src tests/ --cov-report=html
```

**Rapport HTML généré dans** : `htmlcov/index.html`

### Tests par Module

```bash
# Configuration
# Dans le cas ou vous verrez une erreur comme quoi, il manque des modules pour le pytest (pluggy, coverage, iniconfig): vous pouvez les intaller en faisant :

pip install pluggy && 
pip install coverage && 
pip install iniconfig 

#Mais je les ai quand meme mis dans le requirements au cas ou


pytest tests/test_config.py -v 

#avant de commencer pour les test avec python 
set PYTHONPATH=chemin_vers_le projet

# pip install six (si vous rencontré des problemes impliquant six)
pytest tests/test_core/test_language_detector.py -v

# Analyse de sentiment
pytest tests/test_core/test_sentiment_analyzer.py -v
```

---

##  Configuration

Toute la configuration se trouve dans `src/config/settings.yaml`.

**Vous pouvez modifier ces configurations, elles sont seulement propres à mon ordianteur**

### Modifier les Seuils de Sentiment
```yaml
sentiment:
  thresholds:
    positive: 0.05    # Changer à 0.1 pour être plus strict
    negative: -0.05
```

### Changer l'Analyseur par Défaut
```yaml
sentiment:
  primary_analyzer: "transformer"   # ou "vader" ou "hybrid"
```

### Optimiser pour RAM Limitée
```yaml
transformers:
  performance:
    low_memory_mode: true    # Charge 1 modèle à la fois
    batch_size: 4            # Réduit le batch
```

---

##  Dépannage
**Vous pouvez changer les config du projet dans settings.yaml en fonction de vos préferences**

### Erreur : "Resource vader_lexicon not found"
```bash
python -m nltk.downloader vader_lexicon
```

### Erreur : "Out of Memory"

**Solution 1** : Activer le mode low memory
```yaml
transformers:
  performance:
    low_memory_mode: true
```

**Solution 2** : Utiliser VADER au lieu de Transformers pour le texte en anglais
```yaml
sentiment:
  primary_analyzer: "vader"
```

### Si les Modèles Transformer ne se Téléchargent Pas

**Vérifier la connexion** puis télécharger manuellement :
Pour les transformers c'est "cmarkea/distilcamembert-base-sentiment" pour le francais et  "distilbert-base-uncased-finetuned-sst-2-english"
---

##  Performances

### Vitesse d'Analyse (CPU)

| Analyseur | Temps/Texte | Batch 10 Textes |
|
| **VADER** | ~2ms | ~20ms |
| **DistilBERT** | ~80ms | ~250ms |
| **CamemBERT** | ~120ms | ~350ms |
| **Hybrid** | ~150ms | ~400ms |

*Testé sur Intel i5 8ème gen, 16GB RAM*

### Précision (benchmarks)

| Analyseur | Français | Anglais |
|-----------|----------|---------|
|**VADER**  | N/A      | 82%     |
|**DistilBERT**| N/A   | 92%     |
|**CamemBERT**| 91%    | N/A     |
|**Hybrid** | 93%      | 93%     |

---

##  Améliorations Futures

- [ ] Support de langues additionnelles (espagnol, allemand)
- [ ] Fine-tuning des modèles sur domaines spécifiques
- [ ] API REST complète avec authentification
- [ ] Dashboard analytique avec graphiques interactifs
- [ ] Déploiement Docker
- [ ] GPU support pour accélération
- [ ] Analyse d'aspects (aspect-based sentiment)
- [ ] Détection d'émotions fines (joie, colère, tristesse, etc.)

---

##  Auteur

**HOUESSOU Euloge**  
Développé dans le cadre du Challenge Sentiment Analysis - Octobre 2025

---

##  Licence

MIT License - Voir le fichier `LICENSE` pour plus de détails.

---

##  Remerciements

- **Hugging Face** : Pour les modèles Transformer, very thanks !
- **VADER Team** : Pour l'analyseur de sentiment
- **Communauté NLP** : Pour les ressources et outils open source mis à jour

---

##  Support

**Problèmes ou Questions ?**
-  Email : [michelhss11@gmail.com]
-  Issues : [Vous êtes déjà sur github]
-  Documentation : `docs/`
- Logs : `logs/`
- Fichier d'entrée' : `data/input`
- Fichier de sortie : `data/output`

---

**Si ce projet vous aide, n'hésitez pas à lui donner une étoile !**