"""Tests for meta statistics."""
import pytest

from src.models import ExportData
from src.stats.meta import (
    bot_interactions,
    sticker_collectors,
    total_messages,
    active_users,
    date_range,
)

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestBotInteractions:
    """Tests for bot_interactions stat - messages mentioning/replying to bots."""

    def test_returns_list_with_interaction_stats(self, full_export: ExportData):
        result = bot_interactions(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)

    def test_charlie_has_bot_interactions(self, full_export: ExportData):
        """Charlie mentions testbot (msg 13) and replies to testbot (msg 15)."""
        result = bot_interactions(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        charlie = next((r for r in result if r["author_id"] == "300"), None)
        assert charlie is not None
        assert charlie["interaction_count"] == 2

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = bot_interactions(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        if result:
            counts = [item["interaction_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_excludes_bot_authors(self, full_export: ExportData):
        """Bot messages should not be counted."""
        result = bot_interactions(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        author_ids = {r["author_id"] for r in result}
        assert "600" not in author_ids  # testbot

    def test_handles_empty_messages(self):
        result = bot_interactions([])
        assert result == []


class TestStickerCollectors:
    """Tests for sticker_collectors stat - unique stickers per user."""

    def test_returns_list(self, full_export: ExportData):
        result = sticker_collectors(full_export.messages)
        assert isinstance(result, list)

    def test_fixture_no_qualifying_users(self, full_export: ExportData):
        """Fixture users have <3 unique stickers each."""
        result = sticker_collectors(full_export.messages)
        # Eve has PartyBlob (twice), Charlie has WaveBlob = max 2 unique each
        assert len(result) == 0

    def test_handles_empty_messages(self):
        result = sticker_collectors([])
        assert result == []


class TestTotalMessages:
    """Tests for total_messages stat."""

    def test_returns_dict_with_counts(self, full_export: ExportData):
        result = total_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "total_count" in result
        assert "qualified_count" in result
        assert "unqualified_count" in result

    def test_fixture_has_53_messages(self, full_export: ExportData):
        result = total_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["total_count"] == 53

    def test_all_qualified_when_all_authors_included(self, full_export: ExportData):
        result = total_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["qualified_count"] == 53
        assert result["unqualified_count"] == 0

    def test_handles_empty_messages(self):
        result = total_messages([])
        assert result == {"total_count": 0, "qualified_count": 0, "unqualified_count": 0}


class TestActiveUsers:
    """Tests for active_users stat."""

    def test_returns_dict_with_user_counts(self, full_export: ExportData):
        result = active_users(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "total_users" in result
        assert "qualified_users" in result
        assert "user_list" in result

    def test_fixture_has_six_users(self, full_export: ExportData):
        result = active_users(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["total_users"] == 6

    def test_user_list_has_correct_fields(self, full_export: ExportData):
        result = active_users(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        for user in result["user_list"]:
            assert "author_id" in user
            assert "author_name" in user
            assert "message_count" in user

    def test_handles_empty_messages(self):
        result = active_users([])
        assert result == {"total_users": 0, "qualified_users": 0, "user_list": []}


class TestDateRange:
    """Tests for date_range stat."""

    def test_returns_dict_with_dates(self, full_export: ExportData):
        result = date_range(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "first_message" in result
        assert "last_message" in result
        assert "duration_days" in result

    def test_fixture_date_range(self, full_export: ExportData):
        """Fixture spans 2025-01-01 to 2025-01-04."""
        result = date_range(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["first_message"].startswith("2025-01-01")
        assert result["last_message"].startswith("2025-01-04")
        assert result["duration_days"] == 3

    def test_handles_empty_messages(self):
        result = date_range([])
        assert result == {"first_message": None, "last_message": None, "duration_days": 0}

    def test_empty_when_no_qualified(self, full_export: ExportData):
        result = date_range(full_export.messages, qualified_authors=set())
        assert result["first_message"] is None
