"""Tests for activity thresholds and timezone helpers."""
import pytest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from src.models import ExportData, Message, Author
from src.thresholds import (
    MIN_MESSAGES,
    MIN_BEHAVIOR_INSTANCES,
    MIN_REPLIES,
    DEFAULT_TIMEZONE,
    get_qualified_authors,
    filter_qualified_authors,
    convert_to_timezone,
)


class TestThresholdConstants:
    """Test threshold constants are defined correctly."""

    def test_min_messages_is_200(self):
        assert MIN_MESSAGES == 200

    def test_min_behavior_instances_is_3(self):
        assert MIN_BEHAVIOR_INSTANCES == 3

    def test_min_replies_is_5(self):
        assert MIN_REPLIES == 5

    def test_default_timezone_is_moscow(self):
        assert DEFAULT_TIMEZONE == "Europe/Moscow"


class TestGetQualifiedAuthors:
    """Tests for get_qualified_authors helper."""

    def test_returns_set(self, full_export: ExportData):
        result = get_qualified_authors(full_export.messages)
        assert isinstance(result, set)

    def test_empty_messages_returns_empty_set(self):
        result = get_qualified_authors([])
        assert result == set()

    def test_no_qualified_users_with_low_counts(self, full_export: ExportData):
        """Fixture has only 53 messages total, no user has 200+."""
        result = get_qualified_authors(full_export.messages)
        assert result == set()

    def test_qualified_user_with_200_messages(self):
        """User with exactly 200 messages qualifies."""
        author = Author(id="100", name="alice", discriminator="0", nickname=None,
                       color=None, is_bot=False, roles=[], avatar_url=None)
        messages = [
            Message(id=str(i), type="Default", timestamp=datetime(2025, 1, 1, 10, 0,
                   tzinfo=timezone.utc), timestamp_edited=None, call_ended_timestamp=None,
                   is_pinned=False, content="msg", author=author, attachments=[],
                   embeds=[], stickers=[], reactions=[], mentions=[],
                   inline_emojis=[], reference=None)
            for i in range(200)
        ]
        result = get_qualified_authors(messages)
        assert "100" in result

    def test_user_with_199_messages_does_not_qualify(self):
        """User with 199 messages does not qualify."""
        author = Author(id="100", name="alice", discriminator="0", nickname=None,
                       color=None, is_bot=False, roles=[], avatar_url=None)
        messages = [
            Message(id=str(i), type="Default", timestamp=datetime(2025, 1, 1, 10, 0,
                   tzinfo=timezone.utc), timestamp_edited=None, call_ended_timestamp=None,
                   is_pinned=False, content="msg", author=author, attachments=[],
                   embeds=[], stickers=[], reactions=[], mentions=[],
                   inline_emojis=[], reference=None)
            for i in range(199)
        ]
        result = get_qualified_authors(messages)
        assert "100" not in result

    def test_multiple_users_mixed_qualification(self):
        """Mix of qualified and unqualified users."""
        alice = Author(id="100", name="alice", discriminator="0", nickname=None,
                      color=None, is_bot=False, roles=[], avatar_url=None)
        bob = Author(id="200", name="bob", discriminator="0", nickname=None,
                    color=None, is_bot=False, roles=[], avatar_url=None)
        messages = []
        # Alice: 200 messages (qualifies)
        for i in range(200):
            messages.append(Message(
                id=f"a{i}", type="Default",
                timestamp=datetime(2025, 1, 1, 10, 0, tzinfo=timezone.utc),
                timestamp_edited=None, call_ended_timestamp=None, is_pinned=False,
                content="msg", author=alice, attachments=[], embeds=[],
                stickers=[], reactions=[], mentions=[], inline_emojis=[],
                reference=None
            ))
        # Bob: 50 messages (does not qualify)
        for i in range(50):
            messages.append(Message(
                id=f"b{i}", type="Default",
                timestamp=datetime(2025, 1, 1, 10, 0, tzinfo=timezone.utc),
                timestamp_edited=None, call_ended_timestamp=None, is_pinned=False,
                content="msg", author=bob, attachments=[], embeds=[],
                stickers=[], reactions=[], mentions=[], inline_emojis=[],
                reference=None
            ))
        result = get_qualified_authors(messages)
        assert result == {"100"}


class TestFilterQualifiedAuthors:
    """Tests for filter_qualified_authors helper."""

    def test_filters_results_by_qualified_set(self):
        """Only results for qualified authors are returned."""
        results = [
            {"author_id": "100", "author_name": "alice", "count": 250},
            {"author_id": "200", "author_name": "bob", "count": 50},
            {"author_id": "300", "author_name": "charlie", "count": 300},
        ]
        qualified = {"100", "300"}
        filtered = filter_qualified_authors(results, qualified)
        assert len(filtered) == 2
        assert filtered[0]["author_id"] == "100"
        assert filtered[1]["author_id"] == "300"

    def test_empty_qualified_returns_empty(self):
        results = [{"author_id": "100", "count": 50}]
        filtered = filter_qualified_authors(results, set())
        assert filtered == []

    def test_empty_results_returns_empty(self):
        filtered = filter_qualified_authors([], {"100", "200"})
        assert filtered == []

    def test_preserves_order(self):
        """Order of results is preserved."""
        results = [
            {"author_id": "300", "value": 1},
            {"author_id": "100", "value": 2},
            {"author_id": "200", "value": 3},
        ]
        qualified = {"100", "200", "300"}
        filtered = filter_qualified_authors(results, qualified)
        assert [r["author_id"] for r in filtered] == ["300", "100", "200"]


class TestConvertToTimezone:
    """Tests for timezone conversion helper."""

    def test_converts_utc_to_moscow(self):
        """Moscow is UTC+3."""
        utc_dt = datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc)
        moscow_dt = convert_to_timezone(utc_dt, "Europe/Moscow")
        assert moscow_dt.hour == 15  # 12 + 3 = 15
        assert moscow_dt.tzinfo == ZoneInfo("Europe/Moscow")

    def test_converts_utc_to_new_york(self):
        """New York is UTC-5 in winter."""
        utc_dt = datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc)
        ny_dt = convert_to_timezone(utc_dt, "America/New_York")
        assert ny_dt.hour == 7  # 12 - 5 = 7
        assert ny_dt.tzinfo == ZoneInfo("America/New_York")

    def test_handles_day_change_forward(self):
        """Conversion can push to next day."""
        utc_dt = datetime(2025, 1, 1, 22, 0, tzinfo=timezone.utc)
        moscow_dt = convert_to_timezone(utc_dt, "Europe/Moscow")
        assert moscow_dt.day == 2  # 22 + 3 = 25, wraps to next day
        assert moscow_dt.hour == 1

    def test_handles_day_change_backward(self):
        """Conversion can pull to previous day."""
        utc_dt = datetime(2025, 1, 2, 3, 0, tzinfo=timezone.utc)
        ny_dt = convert_to_timezone(utc_dt, "America/New_York")
        assert ny_dt.day == 1  # 3 - 5 = -2, wraps to previous day
        assert ny_dt.hour == 22

    def test_default_timezone_parameter(self):
        """Default timezone is Moscow."""
        utc_dt = datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc)
        result = convert_to_timezone(utc_dt)
        assert result.tzinfo == ZoneInfo(DEFAULT_TIMEZONE)

    def test_preserves_date_for_same_day(self):
        """When conversion stays on same day, date is correct."""
        utc_dt = datetime(2025, 6, 15, 12, 0, tzinfo=timezone.utc)
        moscow_dt = convert_to_timezone(utc_dt, "Europe/Moscow")
        assert moscow_dt.date().isoformat() == "2025-06-15"
