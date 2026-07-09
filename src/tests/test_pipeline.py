"""
Tests for the Helix Lending pipeline.
"""

import pytest

from pipeline.loaders import LoanLoader, PaymentLoader
from pipeline.transformers import DataTransformer
from pipeline.writer import OutputWriter


def test_loan_loader_initialization():
    """Test that LoanLoader can be initialized with a filepath."""
    loader = LoanLoader("test.csv")
    assert loader.filepath == "test.csv"


def test_payment_loader_initialization():
    """Test that PaymentLoader can be initialized with a filepath."""
    loader = PaymentLoader("test.jsonl")
    assert loader.filepath == "test.jsonl"


def test_data_transformer_initialization():
    """Test that DataTransformer can be initialized."""
    transformer = DataTransformer()
    assert transformer is not None


def test_output_writer_initialization(tmp_path):
    """Test that OutputWriter creates the output directory."""
    writer = OutputWriter(str(tmp_path / "out"))
    assert writer.output_dir.endswith("out")
