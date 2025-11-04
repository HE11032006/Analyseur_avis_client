"""
Tests pour ReportGenerator
===========================
"""

import pytest
import json
import tempfile
from pathlib import Path

from src.core.rapport.report_gene import ReportGenerator


@pytest.fixture
def generator():
    return ReportGenerator()


@pytest.fixture
def sample_results():
    return [
        {'sentiment': 'POSITIF', 'score': 0.8, 'confidence': 0.9, 'language': 'fr', 'analyzer': 'TransformerAnalyzer'},
        {'sentiment': 'NÉGATIF', 'score': -0.6, 'confidence': 0.85, 'language': 'fr', 'analyzer': 'TransformerAnalyzer'},
        {'sentiment': 'NEUTRE', 'score': 0.02, 'confidence': 0.7, 'language': 'en', 'analyzer': 'VADERAnalyzer'},
        {'sentiment': 'POSITIF', 'score': 0.9, 'confidence': 0.95, 'language': 'fr', 'analyzer': 'HybridAnalyzer'},
    ]


def test_generate_summary(generator, sample_results):
    """Test génération du rapport"""
    summary = generator.generate_summary(sample_results)
    
    assert 'metadata' in summary
    assert 'sentiment_distribution' in summary
    assert 'average_scores' in summary
    
    # Vérifie métadonnées
    assert summary['metadata']['total_reviews'] == 4


def test_sentiment_distribution(generator, sample_results):
    """Test calcul de la distribution"""
    summary = generator.generate_summary(sample_results)
    
    dist = summary['sentiment_distribution']
    assert dist['positive']['count'] == 2
    assert dist['negative']['count'] == 1
    assert dist['neutral']['count'] == 1
    
    # Vérifie pourcentages
    assert dist['positive']['percentage'] == 50.0
    assert dist['negative']['percentage'] == 25.0


def test_average_scores(generator, sample_results):
    """Test calcul des scores moyens"""
    summary = generator.generate_summary(sample_results)
    
    scores = summary['average_scores']
    assert 'overall' in scores
    assert 'positive_avg' in scores
    assert 'negative_avg' in scores


def test_save_summary_json(generator, sample_results, tmp_path):
    """Test sauvegarde au format JSON"""
    summary = generator.generate_summary(sample_results)
    output_path = tmp_path / "summary.json"
    
    generator.save_summary(summary, str(output_path))
    
    assert output_path.exists()
    
    # Vérifie le contenu
    with open(output_path, 'r', encoding='utf-8') as f:
        loaded = json.load(f)
    
    assert loaded['metadata']['total_reviews'] == 4


def test_empty_results(generator):
    """Test avec liste vide"""
    summary = generator.generate_summary([])
    
    assert summary['metadata']['total_reviews'] == 0