"""Pytest configuration and shared fixtures."""
import json
from pathlib import Path
import pytest

from src.parser import load_export
from src.models import ExportData


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def minimal_export_path() -> Path:
    """Path to minimal test fixture."""
    return FIXTURES_DIR / "minimal.json"


@pytest.fixture
def full_export_path() -> Path:
    """Path to comprehensive test fixture."""
    return FIXTURES_DIR / "full.json"


@pytest.fixture
def minimal_export_data(minimal_export_path: Path) -> dict:
    """Load minimal fixture as raw dict."""
    with open(minimal_export_path) as f:
        return json.load(f)


@pytest.fixture
def full_export_data(full_export_path: Path) -> dict:
    """Load full fixture as raw dict."""
    with open(full_export_path) as f:
        return json.load(f)


@pytest.fixture
def minimal_export(minimal_export_path: Path) -> ExportData:
    """Load minimal fixture as parsed ExportData."""
    return load_export(minimal_export_path)


@pytest.fixture
def full_export(full_export_path: Path) -> ExportData:
    """Load full fixture as parsed ExportData."""
    return load_export(full_export_path)
