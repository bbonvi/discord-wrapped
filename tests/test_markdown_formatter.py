"""Tests for markdown formatter."""
import subprocess
from pathlib import Path

import pytest

from src.markdown_formatter import (
    format_markdown,
    _format_number,
    _format_seconds,
    _format_percent,
    _medal,
    _leaderboard,
    _bar_chart,
)


class TestHelperFunctions:
    """Tests for formatting helper functions."""

    def test_format_number_integer(self):
        assert _format_number(1000) == "1 000"
        assert _format_number(1234567) == "1 234 567"
        assert _format_number(42) == "42"

    def test_format_number_float(self):
        assert _format_number(3.14159) == "3,14"
        assert _format_number(1000.5) == "1 000,50"

    def test_format_seconds(self):
        # Default is English
        assert _format_seconds(30, "en") == "30.0 sec"
        assert _format_seconds(90, "en") == "1.5 min"
        assert _format_seconds(3600, "en") == "1.0 h"
        assert _format_seconds(7200, "en") == "2.0 h"
        # Russian
        assert _format_seconds(30, "ru") == "30.0 сек"
        assert _format_seconds(90, "ru") == "1.5 мин"
        assert _format_seconds(3600, "ru") == "1.0 ч"

    def test_format_percent(self):
        assert _format_percent(0.5) == "50.0%"
        assert _format_percent(0.123) == "12.3%"
        assert _format_percent(1.0) == "100.0%"

    def test_medal(self):
        assert _medal(1) == "🥇"
        assert _medal(2) == "🥈"
        assert _medal(3) == "🥉"
        assert _medal(4) == ""
        assert _medal(10) == ""

    def test_leaderboard_empty(self):
        assert _leaderboard([], "count", "items", "en") == "_No data_\n"
        assert _leaderboard([], "count", "элементов", "ru") == "_Нет данных_\n"

    def test_leaderboard_basic(self):
        items = [
            {"author_id": "1", "author_name": "Alice", "count": 100},
            {"author_id": "2", "author_name": "Bob", "count": 50},
            {"author_id": "3", "author_name": "Charlie", "count": 25},
        ]
        result = _leaderboard(items, "count", "messages", "en")
        assert "🥇 <@1>" in result
        assert "100 messages" in result
        assert "🥈 <@2>" in result
        assert "🥉 <@3>" in result

    def test_leaderboard_respects_top_n(self):
        items = [{"author_id": str(i), "author_name": f"User{i}", "count": 100-i} for i in range(20)]
        result = _leaderboard(items, "count", "items", "en", top_n=5)
        assert "<@0>" in result
        assert "<@4>" in result
        assert "<@5>" not in result

    def test_bar_chart_empty(self):
        assert _bar_chart({}, "en") == "_No data_\n"
        assert _bar_chart({}, "ru") == "_Нет данных_\n"

    def test_bar_chart_basic(self):
        data = {"A": 10, "B": 5}
        result = _bar_chart(data, "en")
        assert "A" in result
        assert "B" in result
        assert "▪" in result


class TestFormatMarkdown:
    """Tests for main format_markdown function."""

    @pytest.fixture
    def minimal_stats_data(self):
        """Minimal valid stats structure for testing."""
        return {
            "config": {
                "timezone": "UTC",
                "thresholds": {"min_messages": 200},
            },
            "guild": {"id": "123", "name": "Test Guild"},
            "channel": {"id": "456", "name": "general"},
            "stats": {
                "date_range": {
                    "first_message": "2024-01-01T00:00:00+00:00",
                    "last_message": "2024-12-31T23:59:59+00:00",
                    "duration_days": 365,
                },
                "total_messages": {"total_count": 10000, "qualified_count": 9000},
                "active_users": {"total_users": 50, "qualified_users": 30},
                "top_posters": [
                    {"author_id": "1", "author_name": "Alice", "count": 5000},
                    {"author_id": "2", "author_name": "Bob", "count": 3000},
                ],
                "top_chatters_by_words": [
                    {"author_id": "1", "author_name": "Alice", "word_count": 50000},
                ],
                "active_hours": {str(i): i * 100 for i in range(24)},
                "active_days": {"Monday": 1000, "Tuesday": 1200},
                "peak_day": {"date": "2024-06-15", "count": 500},
                "message_streaks": [],
                "top_emojis_used": [],
                "top_reaction_emojis": [],
                "custom_vs_unicode_ratio": {"total": 0, "custom_ratio": 0},
                "reaction_kings": [],
                "reaction_givers": [],
                "most_reacted_messages": [],
                "mutual_admirers": [],
                "reply_pairs": [],
                "reply_chains": [],
                "mention_magnets": [],
                "mention_snipers": [],
                "fastest_responders": [],
                "conversation_killers": [],
                "zombie_revivers": [],
                "monologue_kings": [],
                "question_askers": [],
                "essay_writers": [],
                "one_word_responders": [],
                "capslock_enthusiasts": [],
                "ghost_editors": [],
                "emoji_only_posters": [],
                "self_repliers": [],
                "attachment_breakdown": {"total": 0},
                "top_attachment_posters": [],
                "link_sharers": [],
                "link_domain_breakdown": [],
                "gif_posters": [],
                "sticker_enthusiasts": [],
                "avg_message_length": {"global_avg": 0},
                "most_used_words": [],
                "longest_messages": [],
                "pinned_authors": [],
                "bot_interactions": [],
                "weekend_vs_weekday": [],
                "duplicate_messages": [],
                "night_owls_early_birds": [],
                "monthly_trends": [],
            },
        }

    def test_produces_markdown_string(self, minimal_stats_data):
        result = format_markdown(minimal_stats_data)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_includes_header(self, minimal_stats_data):
        result = format_markdown(minimal_stats_data)
        assert "# 📊 Discord Wrapped: Test Guild" in result
        assert "#general" in result

    def test_includes_date_range(self, minimal_stats_data):
        # Default is now English
        result = format_markdown(minimal_stats_data)
        assert "1 January 2024" in result
        assert "31 December 2024" in result
        assert "365 days" in result

    def test_includes_summary_stats(self, minimal_stats_data):
        result = format_markdown(minimal_stats_data)
        assert "10 000" in result  # total messages
        assert "30" in result  # qualified users

    def test_includes_top_posters(self, minimal_stats_data):
        result = format_markdown(minimal_stats_data)
        assert "<@1>" in result  # Discord mention format
        assert "5 000 messages" in result

    def test_includes_timezone_footer(self, minimal_stats_data):
        result = format_markdown(minimal_stats_data)
        assert "Timezone: UTC" in result

    def test_handles_empty_stats_gracefully(self, minimal_stats_data):
        """Empty arrays should not cause errors."""
        minimal_stats_data["stats"]["top_posters"] = []
        result = format_markdown(minimal_stats_data)
        assert isinstance(result, str)
        assert "Most Active Members" in result


class TestCLIMarkdownOutput:
    """CLI tests for markdown output format."""

    @pytest.fixture
    def full_fixture_path(self):
        return Path(__file__).parent / "fixtures" / "full.json"

    def test_format_markdown_produces_md_file(self, full_fixture_path, tmp_path):
        """--format markdown should create .md file."""
        output_path = tmp_path / "output.json"
        md_path = output_path.with_suffix(".md")

        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", str(full_fixture_path),
             "-o", str(output_path), "-f", "markdown", "--timezone", "UTC"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert md_path.exists()
        # JSON should NOT exist with markdown-only
        assert not output_path.exists()

        content = md_path.read_text()
        assert "# 📊 Discord Wrapped" in content

    def test_format_both_produces_both_files(self, full_fixture_path, tmp_path):
        """--format both should create both .json and .md files."""
        output_path = tmp_path / "output.json"
        md_path = output_path.with_suffix(".md")

        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", str(full_fixture_path),
             "-o", str(output_path), "-f", "both", "--timezone", "UTC"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert output_path.exists()
        assert md_path.exists()

    def test_format_json_default(self, full_fixture_path, tmp_path):
        """Default format should be JSON only."""
        output_path = tmp_path / "output.json"
        md_path = output_path.with_suffix(".md")

        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", str(full_fixture_path),
             "-o", str(output_path), "--timezone", "UTC"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert output_path.exists()
        assert not md_path.exists()

    def test_lang_english_default(self, full_fixture_path, tmp_path):
        """Default language should be English."""
        output_path = tmp_path / "output.json"
        md_path = output_path.with_suffix(".md")

        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", str(full_fixture_path),
             "-o", str(output_path), "-f", "markdown", "--timezone", "UTC"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        content = md_path.read_text()
        assert "Most Active Members" in content
        assert "Channel:" in content
        assert "Канал" not in content

    def test_lang_russian_explicit(self, full_fixture_path, tmp_path):
        """--lang ru should produce Russian output."""
        output_path = tmp_path / "output.json"
        md_path = output_path.with_suffix(".md")

        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", str(full_fixture_path),
             "-o", str(output_path), "-f", "markdown", "--lang", "ru", "--timezone", "UTC"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        content = md_path.read_text()
        assert "Самые активные участники" in content
        assert "Канал:" in content
        assert "Channel:" not in content
