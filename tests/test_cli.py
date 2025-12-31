"""Tests for CLI (wrapped.py)."""
import json
import subprocess
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def full_fixture_path():
    return Path(__file__).parent / "fixtures" / "full.json"


class TestCLI:
    """End-to-end CLI tests."""

    def test_runs_successfully(self, full_fixture_path):
        """CLI should run and produce output file."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = subprocess.run(
                ["uv", "run", "python", "wrapped.py", str(full_fixture_path), "-o", str(output_path), "--timezone", "UTC"],
                capture_output=True,
                text=True,
            )
            assert result.returncode == 0
            assert output_path.exists()
        finally:
            output_path.unlink(missing_ok=True)

    def test_output_has_correct_structure(self, full_fixture_path):
        """Output JSON should have config, guild, channel, stats sections."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            subprocess.run(
                ["uv", "run", "python", "wrapped.py", str(full_fixture_path), "-o", str(output_path), "--timezone", "UTC"],
                capture_output=True,
            )

            with open(output_path) as f:
                data = json.load(f)

            assert "config" in data
            assert "guild" in data
            assert "channel" in data
            assert "stats" in data

            # Check config structure
            assert "timezone" in data["config"]
            assert "thresholds" in data["config"]
            assert data["config"]["timezone"] == "UTC"

            # Check guild/channel
            assert data["guild"]["name"] == "Test Server"
            assert data["channel"]["name"] == "main-chat"
        finally:
            output_path.unlink(missing_ok=True)

    def test_stats_has_all_categories(self, full_fixture_path):
        """Output should have all 50 stat keys."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            subprocess.run(
                ["uv", "run", "python", "wrapped.py", str(full_fixture_path), "-o", str(output_path), "--timezone", "UTC"],
                capture_output=True,
            )

            with open(output_path) as f:
                data = json.load(f)

            stats = data["stats"]

            # Core (6)
            assert "top_posters" in stats
            assert "top_chatters_by_words" in stats
            assert "active_hours" in stats
            assert "active_days" in stats
            assert "peak_day" in stats
            assert "message_streaks" in stats

            # Emoji (6)
            assert "top_emojis_used" in stats
            assert "top_reaction_emojis" in stats
            assert "most_reacted_messages" in stats
            assert "reaction_kings" in stats
            assert "reaction_givers" in stats
            assert "custom_vs_unicode_ratio" in stats

            # Content (7)
            assert "top_attachment_posters" in stats
            assert "attachment_breakdown" in stats
            assert "gif_posters" in stats
            assert "sticker_enthusiasts" in stats
            assert "link_sharers" in stats
            assert "link_domain_breakdown" in stats
            assert "pinned_authors" in stats

            # Behavioral (10)
            assert "emoji_only_posters" in stats
            assert "one_word_responders" in stats
            assert "essay_writers" in stats
            assert "question_askers" in stats
            assert "capslock_enthusiasts" in stats
            assert "ghost_editors" in stats
            assert "late_editors" in stats
            assert "monologue_kings" in stats
            assert "self_repliers" in stats
            assert "attachment_only_posts" in stats

            # Temporal (6)
            assert "fastest_responders" in stats
            assert "conversation_killers" in stats
            assert "zombie_revivers" in stats
            assert "weekend_vs_weekday" in stats
            assert "night_owls_early_birds" in stats
            assert "monthly_trends" in stats

            # Social (6)
            assert "reply_pairs" in stats
            assert "reply_chains" in stats
            assert "mention_magnets" in stats
            assert "mention_snipers" in stats
            assert "mutual_admirers" in stats
            assert "ignored_messages" in stats

            # Analysis (4)
            assert "avg_message_length" in stats
            assert "longest_messages" in stats
            assert "most_used_words" in stats
            assert "duplicate_messages" in stats

            # Meta (5)
            assert "bot_interactions" in stats
            assert "sticker_collectors" in stats
            assert "total_messages" in stats
            assert "active_users" in stats
            assert "date_range" in stats

        finally:
            output_path.unlink(missing_ok=True)

    def test_quiet_mode(self, full_fixture_path):
        """Quiet mode should suppress output."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            result = subprocess.run(
                ["uv", "run", "python", "wrapped.py", str(full_fixture_path), "-o", str(output_path), "-q"],
                capture_output=True,
                text=True,
            )
            assert result.returncode == 0
            # Stderr should be empty in quiet mode
            assert result.stderr.strip() == ""
        finally:
            output_path.unlink(missing_ok=True)

    def test_timezone_flag(self, full_fixture_path):
        """Timezone flag should be reflected in config."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            output_path = Path(f.name)

        try:
            subprocess.run(
                ["uv", "run", "python", "wrapped.py", str(full_fixture_path), "-o", str(output_path), "--timezone", "America/New_York"],
                capture_output=True,
            )

            with open(output_path) as f:
                data = json.load(f)

            assert data["config"]["timezone"] == "America/New_York"
        finally:
            output_path.unlink(missing_ok=True)

    def test_file_not_found(self):
        """Should error on missing file."""
        result = subprocess.run(
            ["uv", "run", "python", "wrapped.py", "/nonexistent/file.json"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 1
        assert "not found" in result.stderr.lower()
