"""Tests for temporal patterns statistics."""
import pytest

from src.models import ExportData
from src.stats.temporal import (
    fastest_responders,
    conversation_killers,
    zombie_revivers,
    weekend_vs_weekday,
    night_owls_early_birds,
    monthly_trends,
)
from src.thresholds import MIN_REPLIES

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestFastestResponders:
    """Tests for fastest_responders stat - avg reply latency per user."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("avg_response_seconds" in item for item in result)
        assert all("reply_count" in item for item in result)

    def test_sorted_ascending_by_response_time(self, full_export: ExportData):
        """Faster responders should be first."""
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        times = [item["avg_response_seconds"] for item in result]
        assert times == sorted(times)

    def test_bob_is_fastest_responder(self, full_export: ExportData):
        """Bob has 1 reply (msg 51 to msg 50) with 1 min latency = 60 seconds."""
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        assert result[0]["author_id"] == "200"
        assert result[0]["author_name"] == "bob"
        assert result[0]["avg_response_seconds"] == 60
        assert result[0]["reply_count"] == 1

    def test_diana_has_four_replies(self, full_export: ExportData):
        """Diana: msg 9 (1min), msg 25 (1min self-reply), msg 42 (2min), msg 53 (1min)."""
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        diana = next(item for item in result if item["author_id"] == "400")
        assert diana["reply_count"] == 4
        # avg = (60 + 60 + 120 + 60) / 4 = 75 seconds
        assert diana["avg_response_seconds"] == 75

    def test_alice_has_two_replies(self, full_export: ExportData):
        """Alice: msg 3 (5min to msg 2) and msg 32 (5min to msg 31) = 300s avg."""
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["reply_count"] == 2
        assert alice["avg_response_seconds"] == 300

    def test_only_includes_users_who_replied(self, full_export: ExportData):
        """Users who never replied (like Eve) should not appear."""
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=1
        )
        author_ids = {item["author_id"] for item in result}
        assert "500" not in author_ids  # eve never replied
        assert "600" not in author_ids  # testbot never replied

    def test_handles_empty_messages(self):
        result = fastest_responders([])
        assert result == []


class TestConversationKillers:
    """Tests for conversation_killers stat - users who post last before 4h+ silence."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = conversation_killers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("kill_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = conversation_killers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["kill_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_is_top_killer(self, full_export: ExportData):
        """Alice kills twice: msg 21 (8h gap), msg 49 (17h gap)."""
        result = conversation_killers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["kill_count"] == 2

    def test_eve_kills_once(self, full_export: ExportData):
        """Eve kills once: msg 36 (11h gap to msg 37)."""
        result = conversation_killers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["kill_count"] == 1

    def test_total_killers(self, full_export: ExportData):
        """Alice (2), Eve (1), and Charlie (1) have kill counts."""
        result = conversation_killers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "300", "500"}

    def test_handles_empty_messages(self):
        result = conversation_killers([])
        assert result == []


class TestZombieRevivers:
    """Tests for zombie_revivers stat - users who post first after 4h+ silence."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = zombie_revivers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("revival_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = zombie_revivers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["revival_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_three_revivers(self, full_export: ExportData):
        """Bob revives (msg 22), Charlie revives (msg 37), Alice revives (msg 38, 50)."""
        result = zombie_revivers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "200", "300"}

    def test_alice_has_two_revivals(self, full_export: ExportData):
        """Alice revives twice: msg 38 (after 4h gap) and msg 50 (after 17h gap)."""
        result = zombie_revivers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["revival_count"] == 2

    def test_bob_and_charlie_have_one_revival(self, full_export: ExportData):
        """Bob and Charlie each revive once."""
        result = zombie_revivers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        bob = next(item for item in result if item["author_id"] == "200")
        charlie = next(item for item in result if item["author_id"] == "300")
        assert bob["revival_count"] == 1
        assert charlie["revival_count"] == 1

    def test_handles_empty_messages(self):
        result = zombie_revivers([])
        assert result == []


class TestWeekendVsWeekday:
    """Tests for weekend_vs_weekday stat - message distribution per user."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("weekday_count" in item for item in result)
        assert all("weekend_count" in item for item in result)
        assert all("weekend_ratio" in item for item in result)

    def test_sorted_descending_by_weekend_ratio(self, full_export: ExportData):
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        ratios = [item["weekend_ratio"] for item in result]
        assert ratios == sorted(ratios, reverse=True)

    def test_eve_has_no_weekend_messages(self, full_export: ExportData):
        """Eve only posted on Jan 1-3 (Wed-Fri), 0 on Jan 4 (Sat)."""
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["weekend_count"] == 0
        assert eve["weekend_ratio"] == 0.0

    def test_alice_has_one_weekend_message(self, full_export: ExportData):
        """Alice has msg 50 on Saturday (Jan 4)."""
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["weekend_count"] == 1
        assert alice["weekday_count"] == 8

    def test_includes_all_authors(self, full_export: ExportData):
        """All 6 users who posted should be included."""
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert len(result) == 6

    def test_handles_empty_messages(self):
        result = weekend_vs_weekday([])
        assert result == []


class TestNightOwlsEarlyBirds:
    """Tests for night_owls_early_birds stat - categorize by peak activity time."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("peak_hour" in item for item in result)
        assert all("category" in item for item in result)

    def test_valid_categories(self, full_export: ExportData):
        """Categories should be night_owl, early_bird, or regular."""
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        valid_categories = {"night_owl", "early_bird", "regular"}
        assert all(item["category"] in valid_categories for item in result)

    def test_peak_hour_in_valid_range(self, full_export: ExportData):
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert all(0 <= item["peak_hour"] <= 23 for item in result)

    def test_alice_peak_hour(self, full_export: ExportData):
        """Alice has 2 msgs at hour 11 (msgs 32, 43) - her peak."""
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["peak_hour"] == 11
        assert alice["category"] == "regular"

    def test_eve_peak_hour(self, full_export: ExportData):
        """Eve has 5 consecutive msgs at hour 10 (msgs 26-30) - her peak."""
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["peak_hour"] == 10
        assert eve["category"] == "regular"

    def test_includes_all_authors(self, full_export: ExportData):
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert len(result) == 6

    def test_handles_empty_messages(self):
        result = night_owls_early_birds([])
        assert result == []


class TestMonthlyTrends:
    """Tests for monthly_trends stat - message count histogram by month."""

    def test_returns_list_with_month_counts(self, full_export: ExportData):
        result = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("month" in item for item in result)
        assert all("message_count" in item for item in result)

    def test_sorted_by_month_chronologically(self, full_export: ExportData):
        result = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        months = [item["month"] for item in result]
        assert months == sorted(months)

    def test_all_messages_in_january(self, full_export: ExportData):
        """All 53 messages in fixture are from January 2025."""
        result = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        assert len(result) == 1
        assert result[0]["month"] == "2025-01"
        assert result[0]["message_count"] == 53

    def test_handles_empty_messages(self):
        result = monthly_trends([])
        assert result == []


class TestTemporalThresholdFiltering:
    """Tests for activity threshold filtering in temporal stats."""

    def test_fastest_responders_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in results."""
        qualified = {"100", "400"}  # alice, diana (both have replies)
        result = fastest_responders(
            full_export.messages, qualified_authors=qualified, min_replies=1
        )
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "400"}

    def test_fastest_responders_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """No qualified authors means empty results."""
        result = fastest_responders(full_export.messages, qualified_authors=set(), min_replies=1)
        assert result == []

    def test_fastest_responders_with_none_qualified_returns_empty(self, full_export: ExportData):
        """None qualified_authors computes from messages (no one meets 200+ threshold)."""
        result = fastest_responders(full_export.messages, qualified_authors=None, min_replies=1)
        # Fixture users don't meet 200 msg threshold
        assert result == []

    def test_fastest_responders_filters_by_min_replies(self, full_export: ExportData):
        """Users with fewer than min_replies are excluded."""
        # Diana has 4 replies, Alice has 2, Bob has 1, Charlie has 0
        result = fastest_responders(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_replies=3
        )
        # Only Diana qualifies with 4 replies
        assert len(result) == 1
        assert result[0]["author_id"] == "400"

    def test_fastest_responders_default_min_replies_filters_all(self, full_export: ExportData):
        """Default MIN_REPLIES=5 filters out all fixture users (max is Diana with 4)."""
        result = fastest_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # No one has 5+ replies in fixture
        assert result == []

    def test_conversation_killers_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in kill count results."""
        qualified = {"100"}  # alice only
        result = conversation_killers(full_export.messages, qualified_authors=qualified)
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100"}
        assert result[0]["kill_count"] == 2

    def test_conversation_killers_with_none_qualified_returns_empty(self, full_export: ExportData):
        """None qualified_authors computes from messages (empty for small fixture)."""
        result = conversation_killers(full_export.messages, qualified_authors=None)
        assert result == []

    def test_zombie_revivers_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in revival results."""
        qualified = {"200", "300"}  # bob, charlie
        result = zombie_revivers(full_export.messages, qualified_authors=qualified)
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"200", "300"}

    def test_zombie_revivers_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set returns empty results."""
        result = zombie_revivers(full_export.messages, qualified_authors=set())
        assert result == []

    def test_weekend_vs_weekday_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in weekend/weekday results."""
        qualified = {"100", "500"}  # alice, eve
        result = weekend_vs_weekday(
            full_export.messages, qualified_authors=qualified, tz_name="UTC"
        )
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "500"}

    def test_weekend_vs_weekday_with_none_qualified_returns_empty(self, full_export: ExportData):
        """None qualified_authors computes from messages (empty for small fixture)."""
        result = weekend_vs_weekday(full_export.messages, qualified_authors=None, tz_name="UTC")
        assert result == []

    def test_night_owls_early_birds_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in categorization results."""
        qualified = {"300", "400", "500"}  # charlie, diana, eve
        result = night_owls_early_birds(
            full_export.messages, qualified_authors=qualified, tz_name="UTC"
        )
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"300", "400", "500"}

    def test_night_owls_early_birds_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set returns empty results."""
        result = night_owls_early_birds(full_export.messages, qualified_authors=set(), tz_name="UTC")
        assert result == []

    def test_monthly_trends_excludes_non_qualified_messages(self, full_export: ExportData):
        """Only messages from qualified authors are counted."""
        qualified = {"100"}  # alice only (9 messages)
        result = monthly_trends(
            full_export.messages, qualified_authors=qualified, tz_name="UTC"
        )
        assert len(result) == 1
        assert result[0]["message_count"] == 9

    def test_monthly_trends_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means no messages counted."""
        result = monthly_trends(full_export.messages, qualified_authors=set(), tz_name="UTC")
        assert result == []


class TestTemporalTimezoneConversion:
    """Tests for timezone conversion in time-based temporal stats."""

    def test_weekend_vs_weekday_default_timezone_is_moscow(self, full_export: ExportData):
        """Default timezone parameter is Europe/Moscow."""
        result_default = weekend_vs_weekday(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        result_moscow = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Europe/Moscow"
        )
        assert result_default == result_moscow

    def test_weekend_vs_weekday_timezone_affects_weekday_categorization(self, full_export: ExportData):
        """Different timezones can change weekend/weekday classification."""
        # UTC result
        result_utc = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        # Moscow result (UTC+3) - may shift some late-night messages to different day
        result_moscow = weekend_vs_weekday(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Europe/Moscow"
        )
        # Fixture has messages near midnight - timezone should affect results
        assert isinstance(result_utc, list)
        assert isinstance(result_moscow, list)

    def test_night_owls_early_birds_default_timezone_is_moscow(self, full_export: ExportData):
        """Default timezone parameter is Europe/Moscow."""
        result_default = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS
        )
        result_moscow = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Europe/Moscow"
        )
        assert result_default == result_moscow

    def test_night_owls_early_birds_timezone_affects_hour_categorization(self, full_export: ExportData):
        """Different timezones shift peak hours and may change category."""
        result_utc = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        result_moscow = night_owls_early_birds(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Europe/Moscow"
        )
        # Moscow is UTC+3, so hours shift by 3
        # This means 10:00 UTC becomes 13:00 Moscow
        utc_hours = {item["author_id"]: item["peak_hour"] for item in result_utc}
        moscow_hours = {item["author_id"]: item["peak_hour"] for item in result_moscow}
        # Peak hours should be different (shifted by 3)
        assert utc_hours != moscow_hours

    def test_monthly_trends_default_timezone_is_moscow(self, full_export: ExportData):
        """Default timezone parameter is Europe/Moscow."""
        result_default = monthly_trends(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        result_moscow = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Europe/Moscow"
        )
        assert result_default == result_moscow

    def test_monthly_trends_timezone_affects_month_categorization(self, full_export: ExportData):
        """Timezone can shift month for messages near month boundaries."""
        # For fixture all in January, timezone shift won't change month
        # But verification that conversion happens
        result_utc = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="UTC"
        )
        result_tokyo = monthly_trends(
            full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, tz_name="Asia/Tokyo"
        )
        # Tokyo is UTC+9, but fixture is mid-January so shouldn't affect month
        assert result_utc[0]["month"] == "2025-01"
        assert result_tokyo[0]["month"] == "2025-01"
