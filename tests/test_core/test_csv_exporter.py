"""
Tests pour CSVExporter
======================
"""

import pytest
import csv
from pathlib import Path

from src.core.rapport.csv_export import CSVExporter


@pytest.fixture
def exporter():
    return CSVExporter()


@pytest.fixture
def sample_reviews():
    return [
        {'review_id': '1', 'review_text': 'Super produit!'},
        {'review_id': '2', 'review_text': 'Très déçu.'},
    ]


@pytest.fixture
def sample_results():
    return [
        {'sentiment': 'POSITIF', 'score': 0.8, 'confidence': 0.9, 'language': 'fr', 'analyzer': 'Transformer'},
        {'sentiment': 'NÉGATIF', 'score': -0.6, 'confidence': 0.85, 'language': 'fr', 'analyzer': 'Transformer'},
    ]


def test_export_csv(exporter, sample_reviews, sample_results, tmp_path):
    """Test export CSV basique"""
    output_path = tmp_path / "results.csv"
    
    exporter.export(sample_reviews, sample_results, str(output_path))
    
    assert output_path.exists()
    
    # Vérifie le contenu
    with open(output_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    assert len(rows) == 2
    assert 'sentiment_final' in rows[0]
    assert rows[0]['sentiment_final'] == 'POSITIF'


def test_csv_preserves_original_columns(exporter, sample_reviews, sample_results, tmp_path):
    """Test que les colonnes originales sont préservées"""
    output_path = tmp_path / "results.csv"
    
    exporter.export(sample_reviews, sample_results, str(output_path))
    
    with open(output_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Colonnes originales préservées
    assert 'review_id' in rows[0]
    assert 'review_text' in rows[0]


def test_csv_adds_analysis_columns(exporter, sample_reviews, sample_results, tmp_path):
    """Test que les colonnes d'analyse sont ajoutées"""
    output_path = tmp_path / "results.csv"
    
    exporter.export(sample_reviews, sample_results, str(output_path))
    
    with open(output_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # Nouvelles colonnes ajoutées
    assert 'sentiment_final' in rows[0]
    assert 'confidence_score' in rows[0]
    assert 'sentiment_score' in rows[0]
    assert 'detected_language' in rows[0]


def test_export_mismatched_lengths_raises_error(exporter, sample_reviews):
    """Test qu'un nombre différent de reviews et résultats lève une erreur"""
    wrong_results = [{'sentiment': 'POSITIF'}]  # Seulement 1 résultat pour 2 reviews
    
    with pytest.raises(ValueError) as exc_info:
        exporter.export(sample_reviews, wrong_results, "output.csv")
    
    assert "Nombre de reviews" in str(exc_info.value)


def test_export_empty_lists(exporter, tmp_path):
    """Test export de listes vides"""
    output_path = tmp_path / "empty.csv"
    
    # Ne devrait pas crasher
    exporter.export([], [], str(output_path))


def test_csv_handles_special_characters(exporter, tmp_path):
    """Test que les caractères spéciaux sont correctement gérés"""
    reviews = [
        {'review_id': '1', 'review_text': 'Très élégant! Prix: 29,99€ 😀'}
    ]
    results = [
        {'sentiment': 'POSITIF', 'score': 0.9, 'confidence': 0.95, 'language': 'fr', 'analyzer': 'Test'}
    ]
    
    output_path = tmp_path / "special_chars.csv"
    exporter.export(reviews, results, str(output_path))
    
    # Vérifie la lecture
    with open(output_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    assert 'é' in rows[0]['review_text']
    assert '€' in rows[0]['review_text']
    assert '😀' in rows[0]['review_text']


def test_csv_column_order(exporter, sample_reviews, sample_results, tmp_path):
    """Test que l'ordre des colonnes est correct"""
    output_path = tmp_path / "ordered.csv"
    
    exporter.export(sample_reviews, sample_results, str(output_path))
    
    with open(output_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
    
    # review_id et review_text doivent être en premier
    assert fieldnames[0] == 'review_id'
    assert fieldnames[1] == 'review_text'
    
    # sentiment_final doit être présent
    assert 'sentiment_final' in fieldnames