#  Guide d'Installation Détaillé

Ce guide vous accompagne pas à pas dans l'installation du Sentiment Analysis Engine.

---

##  Table des Matières

1. [Prérequis Système](#prérequis-système)
2. [Installation Python](#installation-python)
3. [Clone du Repository](#clone-du-repository)
4. [Environnement Virtuel](#environnement-virtuel)
5. [Installation des Dépendances](#installation-des-dépendances)
6. [Téléchargement des Ressources](#téléchargement-des-ressources)
7. [Vérification](#vérification)
8. [Problèmes Courants](#problèmes-courants)

---

##  Prérequis Système

### Configuration Minimale

- **OS** : Windows 10+, macOS 10.14+, ou Linux (Ubuntu 18.04+)
- **CPU** : Processeur 2 cœurs minimum
- **RAM** : 4 GB (8 GB recommandé pour Transformers)
- **Espace disque** : 2 GB libres
- **Connexion** : Internet très fluide (pour téléchargement initial)

### Configuration Recommandée

- **RAM** : 16 GB (8 gb minimumn mais vous pouvez changer les parametres pour qu'il soit adaptable a votre environnement)
- **CPU** : 4 cœurs+
- **GPU** : NVIDIA avec CUDA (optionnel, pour accélération), pour moi j'ai désactivé cette option puisque j'ai pas de GPU

---

##  Installation Python

### Vérifier Python
```bash
python --version
# ou
python3 --version
```

**Version requise** : Python 3.8 ou supérieur

### Installer Python

#### Windows

1. Télécharger depuis [python.org](https://www.python.org/downloads/)
2. Cocher "Add Python to PATH" pendant l'installation
3. Vérifier : `python --version`

#### macOS
```bash
# Avec Homebrew
brew install python@3.11
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

---

##  Clone du Repository

### Via Git
```bash
git clone https://github.com/HE11032006/Analyseur_avis_client.git
cd Analyseur_avis_client
```

### Ou via ZIP

1. Télécharger le ZIP depuis GitHub
2. Extraire dans un dossier
3. Ouvrir le terminal dans ce dossier

**NB :**Vous avez le choix en tout cas 
---

## Environnement Virtuel

### Créer l'environnement
```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

### Activer l'environnement
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

**Indicateur** : `(venv)` apparaît dans le terminal

### Désactiver (quand tu as fini)
```bash
deactivate #pour désactiver
```

---

## Installation des Dépendances

### Upgrade pip (mettez à jour votre pip après avoir activer l'environnement)
```bash
python -m pip install --upgrade pip
```

### Installer requirements.txt
```bash
pip install -r requirements.txt
```

**Temps** : 5-10 minutes selon connexion (un défault de connexion peut entrainer ce qui est mis dans le NB en bas)
**NB :** En raison de certains facteurs, les dépendances des bibliothèques ne sont pas toutes télécharger, assurer vous d'avoir votre pip à jour, et même si vous rencontrez le problème ne vous inquietez pas, vous pouvez voir le deboguage et installer les modules manquantes

### Vérifier qu'il y a eu bien un téléchargement des packages avec ceci
```bash
pip list
```

Tu devrais voir :
- transformers
- torch
- flask
- pandas
- pytest
- ... 

---

## Téléchargement des Ressources  

**NB : Ceci c'est au cas, tous les packages n'ont pas été installé, vous devriez compilé le projet d'abord pour voir si le cli marche bien (alors vous pouvez sautez cette partie et aller vers les tests) dans le cas contraire, surement vous aurez une indication en bas comme quoi :  no module name " "**

### Ressources NLTK 
```bash
python -m nltk.downloader vader_lexicon
python -m nltk.downloader punkt
python -m nltk.downloader stopwords
```

### Modèles Transformer (optionnel - auto-download au premier lancement)
```bash
# Pré-télécharger pour éviter l'attente
python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='cmarkea/distilcamembert-base-sentiment')" [ Pour le modèle français]
python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')" [ Pour le modèle anglais]
```

**Temps** : 5 minutes (~700 MB)

---

##  Vérification

### Test d'importation
```bash
python -c "from src.core.sentiment_analysis.hybrid_analyzer import HybridAnalyzer; print(' OK')"
```

### Lancer les tests
```bash
pytest tests/ -v
```

**Résultat attendu** : Tests passent (peut prendre 2-3 minutes)

### Test CLI
```bash
#C'est la commande en étant dans le répertoire racine du projet 
python -m src.cli.main --version
python -m src.cli.main --help

```

**Output** : `Sentiment Analysis Engine 1.0.0`
**Output** : `Le help du moteur`

---

## Problèmes Courants

### "python: command not found"

**Solution** : Utilise `python3` au lieu de `python` ou l'inverse ça dépends

### "pip: command not found"
```bash
python -m pip install --upgrade pip
```

### "Permission denied"
```bash
# Linux/Mac
sudo chown -R $USER venv/
```

### "Out of memory" pendant tests

**Solution** : Fermer les autres applications, ou skip les tests Transformer:
```bash
pytest tests/ -v -k "not transformer"
pytest tests/test_core/" " #ou vous pouvez quel test vous voulez faire au lieu de tout faire
```

### Erreur SSL
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

---

## Prochaines Étapes

Une fois l'installation terminée :

1. Lire le [Guide d'Utilisation](README.md)
2. Essayer la CLI : `python -m src.cli.main --help`
3. Lancer une analyse test si vous voulez
4. Après compilation du cli pour analyse, vous verrez les resultats dans data/output et dans logs/

---

**Installation réussie ?  Tu es prêt à analyser !**
**Si vous avez aimez le projet, vous pouvez mettre une étoile pour moi, merci !**
