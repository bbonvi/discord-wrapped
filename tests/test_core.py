"""Tests for core activity statistics."""
import pytest
from datetime import date

from src.models import ExportData
from src.stats.core import (
    top_posters,
    top_chatters_by_words,
    active_hours,
    active_days,
    peak_day,
    message_streaks,
)


class TestTopPosters:
    """Tests for top_posters stat - message count ranking by user."""

    def test_returns_dict_with_author_counts(self, full_export: ExportData):
        result = top_posters(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("count" in item for item in result)

    def test_counts_messages_correctly(self, full_export: ExportData):
        result = top_posters(full_export.messages)
        # full.json has 53 messages total
        total = sum(item["count"] for item in result)
        assert total == 53

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = top_posters(full_export.messages)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_correct_top_poster(self, full_export: ExportData):
        """Charlie has 12 messages - highest count."""
        result = top_posters(full_export.messages)
        assert result[0]["author_id"] == "300"
        assert result[0]["author_name"] == "charlie"
        assert result[0]["count"] == 12

    def test_includes_all_authors(self, full_export: ExportData):
        result = top_posters(full_export.messages)
        # 6 unique authors in full.json
        assert len(result) == 6

    def test_handles_empty_messages(self):
        result = top_posters([])
        assert result == []


class TestTopChattersByWords:
    """Tests for top_chatters_by_words - total word count ranking."""

    def test_returns_list_with_word_counts(self, full_export: ExportData):
        result = top_chatters_by_words(full_export.messages)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("word_count" in item for item in result)

    def test_sorted_descending_by_word_count(self, full_export: ExportData):
        result = top_chatters_by_words(full_export.messages)
        counts = [item["word_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_is_top_chatter(self, full_export: ExportData):
        """Alice's essay message (100+ words) should make her top chatter."""
        result = top_chatters_by_words(full_export.messages)
        # Alice has the long essay message (id=11)
        assert result[0]["author_id"] == "100"

    def test_empty_content_counts_as_zero(self, full_export: ExportData):
        """Messages with empty content contribute 0 words."""
        result = top_chatters_by_words(full_export.messages)
        # All authors should be present even if they have some empty messages
        assert len(result) == 6

    def test_handles_empty_messages(self):
        result = top_chatters_by_words([])
        assert result == []


class TestActiveHours:
    """Tests for active_hours - hourly activity histogram [0-23]."""

    def test_returns_dict_with_24_hours(self, full_export: ExportData):
        result = active_hours(full_export.messages)
        assert isinstance(result, dict)
        assert len(result) == 24
        assert all(h in result for h in range(24))

    def test_all_values_are_non_negative_integers(self, full_export: ExportData):
        result = active_hours(full_export.messages)
        assert all(isinstance(v, int) and v >= 0 for v in result.values())

    def test_total_matches_message_count(self, full_export: ExportData):
        result = active_hours(full_export.messages)
        assert sum(result.values()) == 53

    def test_peak_hour_is_ten(self, full_export: ExportData):
        """Hour 10 has the most messages in full.json fixture."""
        result = active_hours(full_export.messages)
        peak = max(result, key=result.get)
        assert peak == 10

    def test_handles_empty_messages(self):
        result = active_hours([])
        assert all(result[h] == 0 for h in range(24))


class TestActiveDays:
    """Tests for active_days - weekday histogram [Mon-Sun]."""

    def test_returns_dict_with_7_days(self, full_export: ExportData):
        result = active_days(full_export.messages)
        assert isinstance(result, dict)
        assert len(result) == 7
        expected_days = ["Monday", "Tuesday", "Wednesday", "Thursday",
                         "Friday", "Saturday", "Sunday"]
        assert all(d in result for d in expected_days)

    def test_all_values_are_non_negative_integers(self, full_export: ExportData):
        result = active_days(full_export.messages)
        assert all(isinstance(v, int) and v >= 0 for v in result.values())

    def test_total_matches_message_count(self, full_export: ExportData):
        result = active_days(full_export.messages)
        assert sum(result.values()) == 53

    def test_wednesday_has_most_messages(self, full_export: ExportData):
        """Jan 1, 2025 is Wednesday with 20 messages (msgs 1-20)."""
        result = active_days(full_export.messages)
        assert result["Wednesday"] == 20

    def test_no_messages_on_unused_days(self, full_export: ExportData):
        """full.json only has Wed-Sat messages."""
        result = active_days(full_export.messages)
        assert result["Sunday"] == 0
        assert result["Monday"] == 0
        assert result["Tuesday"] == 0

    def test_handles_empty_messages(self):
        result = active_days([])
        assert all(result[d] == 0 for d in result)


class TestPeakDay:
    """Tests for peak_day - calendar date with most messages."""

    def test_returns_dict_with_date_and_count(self, full_export: ExportData):
        result = peak_day(full_export.messages)
        assert isinstance(result, dict)
        assert "date" in result
        assert "count" in result

    def test_correct_peak_date(self, full_export: ExportData):
        """Jan 1, 2025 had 20 messages (msgs 1-20) - the most."""
        result = peak_day(full_export.messages)
        assert result["date"] == "2025-01-01"
        assert result["count"] == 20

    def test_handles_empty_messages(self):
        result = peak_day([])
        assert result is None


class TestMessageStreaks:
    """Tests for message_streaks - consecutive active days per user."""

    def test_returns_list_with_streak_info(self, full_export: ExportData):
        result = message_streaks(full_export.messages)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("streak_days" in item for item in result)

    def test_sorted_descending_by_streak(self, full_export: ExportData):
        result = message_streaks(full_export.messages)
        streaks = [item["streak_days"] for item in result]
        assert streaks == sorted(streaks, reverse=True)

    def test_max_streak_is_four_days(self, full_export: ExportData):
        """Alice, Bob, Charlie, Diana all have 4-day streaks (Jan 1-4)."""
        result = message_streaks(full_export.messages)
        assert result[0]["streak_days"] == 4

    def test_eve_has_three_day_streak(self, full_export: ExportData):
        """Eve only posted Jan 1-3, missing Jan 4."""
        result = message_streaks(full_export.messages)
        eve_streak = next(item for item in result if item["author_id"] == "500")
        assert eve_streak["streak_days"] == 3

    def test_bot_has_one_day_streak(self, full_export: ExportData):
        """testbot only posted once on Jan 1."""
        result = message_streaks(full_export.messages)
        bot_streak = next(item for item in result if item["author_id"] == "600")
        assert bot_streak["streak_days"] == 1

    def test_handles_empty_messages(self):
        result = message_streaks([])
        assert result == []
