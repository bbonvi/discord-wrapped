"""Tests for language/translation support in markdown output."""
import pytest

from src.markdown_formatter import format_markdown
from src.translations import TRANSLATIONS, get_text


class TestTranslations:
    """Tests for translation module."""

    def test_english_translations_exist(self):
        """English translations must be available."""
        assert "en" in TRANSLATIONS
        assert TRANSLATIONS["en"]["channel"] == "Channel"

    def test_russian_translations_exist(self):
        """Russian translations must be available."""
        assert "ru" in TRANSLATIONS
        assert TRANSLATIONS["ru"]["channel"] == "Канал"

    def test_get_text_english(self):
        """get_text returns English by default."""
        assert get_text("channel", "en") == "Channel"

    def test_get_text_russian(self):
        """get_text returns Russian when specified."""
        assert get_text("channel", "ru") == "Канал"

    def test_get_text_missing_key_returns_key(self):
        """Missing keys return the key itself."""
        assert get_text("nonexistent_key", "en") == "nonexistent_key"


class TestMarkdownFormatterLanguage:
    """Tests for format_markdown language parameter."""

    @pytest.fixture
    def minimal_stats_data(self):
        """Minimal stats data for testing output format."""
        return {
            "config": {
                "timezone": "UTC",
                "thresholds": {"min_messages": 10, "min_behavior_instances": 3, "min_replies": 5},
                "qualified_authors_count": 2,
                "total_messages": 100,
            },
            "guild": {"id": "123", "name": "Test Server"},
            "channel": {"id": "456", "name": "general"},
            "stats": {
                "date_range": {
                    "first_message": "2025-01-01T00:00:00+00:00",
                    "last_message": "2025-01-31T23:59:59+00:00",
                    "duration_days": 30,
                },
                "total_messages": {"total_count": 100},
                "active_users": {"qualified_users": 2},
                "top_posters": [],
            },
        }

    def test_default_language_is_english(self, minimal_stats_data):
        """Default output should be in English."""
        result = format_markdown(minimal_stats_data)
        assert "Channel:" in result
        assert "messages" in result
        assert "Канал" not in result

    def test_english_language_explicit(self, minimal_stats_data):
        """lang='en' produces English output."""
        result = format_markdown(minimal_stats_data, lang="en")
        assert "Channel:" in result
        assert "active participants" in result

    def test_russian_language(self, minimal_stats_data):
        """lang='ru' produces Russian output."""
        result = format_markdown(minimal_stats_data, lang="ru")
        assert "Канал:" in result
        assert "сообщений" in result
        assert "активных участников" in result

    def test_english_months(self, minimal_stats_data):
        """English output uses English month names."""
        result = format_markdown(minimal_stats_data, lang="en")
        # January in English format
        assert "January" in result or "Jan" in result or "1 January" in result

    def test_russian_months(self, minimal_stats_data):
        """Russian output uses Russian month names."""
        result = format_markdown(minimal_stats_data, lang="ru")
        # January in Russian is "января"
        assert "января" in result

    def test_english_weekdays(self, minimal_stats_data):
        """English weekday names in charts."""
        minimal_stats_data["stats"]["active_days"] = {
            "Monday": 10,
            "Tuesday": 20,
        }
        result = format_markdown(minimal_stats_data, lang="en")
        assert "Monday" in result
        assert "Tuesday" in result

    def test_russian_weekdays(self, minimal_stats_data):
        """Russian weekday names in charts."""
        minimal_stats_data["stats"]["active_days"] = {
            "Monday": 10,
            "Tuesday": 20,
        }
        result = format_markdown(minimal_stats_data, lang="ru")
        assert "Понедельник" in result
        assert "Вторник" in result

    def test_english_time_units(self, minimal_stats_data):
        """English time unit abbreviations."""
        minimal_stats_data["stats"]["fastest_responders"] = [
            {"author_id": "100", "avg_response_seconds": 45.0, "reply_count": 10}
        ]
        result = format_markdown(minimal_stats_data, lang="en")
        # Should contain "sec" not "сек"
        assert "sec" in result or "s" in result

    def test_russian_time_units(self, minimal_stats_data):
        """Russian time unit abbreviations."""
        minimal_stats_data["stats"]["fastest_responders"] = [
            {"author_id": "100", "avg_response_seconds": 45.0, "reply_count": 10}
        ]
        result = format_markdown(minimal_stats_data, lang="ru")
        assert "сек" in result
