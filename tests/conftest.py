"""Pytest configuration and shared fixtures."""
import json
from datetime import datetime, timezone
from pathlib import Path
import pytest

from src.parser import load_export
from src.models import ExportData, Message, Author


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


@pytest.fixture
def make_message():
    """Factory fixture to create Message objects for testing."""
    def _make_message(
        id: str = "1",
        author_id: str = "100",
        author_name: str = "TestUser",
        content: str = "",
        is_bot: bool = False,
    ) -> Message:
        return Message(
            id=id,
            type="Default",
            timestamp=datetime.now(timezone.utc),
            author=Author(id=author_id, name=author_name, is_bot=is_bot),
            content=content,
        )
    return _make_message
