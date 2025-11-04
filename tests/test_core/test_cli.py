"""
Tests pour l'interface CLI
===========================

Note : Tests principalement d'intégration
"""

import pytest
import sys
from unittest.mock import patch, MagicMock
from pathlib import Path

from src.cli.main import parse_arguments, setup_logging


def test_parse_arguments_defaults():
    """Test parsing avec arguments par défaut"""
    with patch.object(sys, 'argv', ['prog', '--input', 'test.json']):
        args = parse_arguments()
        
        assert args.input == 'test.json'
        assert args.output_dir == 'data/output'
        assert args.analyzer == 'hybrid'
        assert args.strategy == 'fallback'
        assert args.log_level == 'INFO'


def test_parse_arguments_custom():
    """Test parsing avec arguments personnalisés"""
    with patch.object(sys, 'argv', [
        'prog',
        '--input', 'custom.json',
        '--output-dir', 'custom_output',
        '--analyzer', 'transformer',
        '--log-level', 'DEBUG',
        '--quiet'
    ]):
        args = parse_arguments()
        
        assert args.input == 'custom.json'
        assert args.output_dir == 'custom_output'
        assert args.analyzer == 'transformer'
        assert args.log_level == 'DEBUG'
        assert args.quiet is True


def test_setup_logging(tmp_path):
    """Test configuration du logging"""
    log_file = tmp_path / "test.log"
    
    setup_logging('INFO', str(log_file))
    
    # Vérifie que le fichier de log est créé
    assert log_file.exists()