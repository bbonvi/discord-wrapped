"""Tests for content analysis statistics."""
import pytest

from src.models import ExportData
from src.stats.analysis import (
    avg_message_length,
    longest_messages,
    most_used_words,
    duplicate_messages,
)

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestAvgMessageLength:
    """Tests for avg_message_length stat."""

    def test_returns_dict_with_per_author_and_global(self, full_export: ExportData):
        result = avg_message_length(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "per_author" in result
        assert "global_avg" in result
        assert isinstance(result["per_author"], list)
        assert isinstance(result["global_avg"], float)

    def test_per_author_has_correct_fields(self, full_export: ExportData):
        result = avg_message_length(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        for item in result["per_author"]:
            assert "author_id" in item
            assert "author_name" in item
            assert "avg_words" in item
            assert "total_words" in item
            assert "message_count" in item

    def test_sorted_descending_by_avg_words(self, full_export: ExportData):
        result = avg_message_length(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        avgs = [item["avg_words"] for item in result["per_author"]]
        assert avgs == sorted(avgs, reverse=True)

    def test_handles_empty_messages(self):
        result = avg_message_length([])
        assert result == {"per_author": [], "global_avg": 0.0}

    def test_threshold_filters_authors(self, full_export: ExportData):
        """When qualified_authors is empty, should return empty."""
        result = avg_message_length(full_export.messages, qualified_authors=set())
        assert result["per_author"] == []
        assert result["global_avg"] == 0.0


class TestLongestMessages:
    """Tests for longest_messages stat."""

    def test_returns_list_with_message_stats(self, full_export: ExportData):
        result = longest_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("message_id" in item for item in result)
        assert all("word_count" in item for item in result)
        assert all("content_preview" in item for item in result)

    def test_sorted_descending_by_word_count(self, full_export: ExportData):
        result = longest_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["word_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_essay_is_longest(self, full_export: ExportData):
        """Message 11 (Alice's essay) should be the longest."""
        result = longest_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        top = result[0]
        assert top["message_id"] == "11"
        assert top["author_id"] == "100"
        assert top["word_count"] > 50  # It's an essay

    def test_respects_top_n(self, full_export: ExportData):
        result = longest_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, top_n=3)
        assert len(result) <= 3

    def test_handles_empty_messages(self):
        result = longest_messages([])
        assert result == []


class TestMostUsedWords:
    """Tests for most_used_words stat."""

    def test_returns_list_with_word_stats(self, full_export: ExportData):
        result = most_used_words(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert all("word" in item for item in result)
        assert all("count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = most_used_words(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_excludes_stopwords(self, full_export: ExportData):
        result = most_used_words(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        words = {item["word"] for item in result}
        # Common stopwords should not appear
        assert "the" not in words
        assert "and" not in words
        assert "is" not in words

    def test_handles_empty_messages(self):
        result = most_used_words([])
        assert result == []

    def test_respects_min_length(self, full_export: ExportData):
        result = most_used_words(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS, min_length=5)
        for item in result:
            assert len(item["word"]) >= 5


class TestDuplicateMessages:
    """Tests for duplicate_messages stat."""

    def test_returns_list_with_duplicate_stats(self, full_export: ExportData):
        result = duplicate_messages(full_export.messages)
        assert isinstance(result, list)
        # May be empty if no duplicates meet threshold

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = duplicate_messages(full_export.messages)
        if result:  # Only check if there are results
            counts = [item["count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_fixture_has_no_qualifying_duplicates(self, full_export: ExportData):
        """Fixture only has 2 copies of 'Same message again' - needs 3 for threshold."""
        result = duplicate_messages(full_export.messages)
        assert len(result) == 0

    def test_handles_empty_messages(self):
        result = duplicate_messages([])
        assert result == []

    def test_requires_three_instances(self, full_export: ExportData):
        """All duplicates should have count >= 3."""
        result = duplicate_messages(full_export.messages)
        for item in result:
            assert item["count"] >= 3

    def test_respects_min_length(self, full_export: ExportData):
        """Short messages (< min_length) should be excluded."""
        # With min_length=100 (default), fixture has no qualifying duplicates
        result = duplicate_messages(full_export.messages)
        # Fixture's "Same message again" is only 19 chars, won't qualify
        assert len(result) == 0

    def test_requires_multiple_authors(self, full_export: ExportData):
        """Duplicates need at least 2 different authors by default."""
        result = duplicate_messages(full_export.messages, min_length=10, min_authors=2)
        for item in result:
            assert item["author_count"] >= 2

    def test_excludes_emoji_only_messages(self, make_message):
        """Emoji-only duplicates should be excluded."""
        emoji_content = "😀" * 50  # 50 emojis = 200 chars (>100 min_length)
        messages = [
            make_message(id="1", author_id="u1", author_name="Alice", content=emoji_content),
            make_message(id="2", author_id="u2", author_name="Bob", content=emoji_content),
            make_message(id="3", author_id="u3", author_name="Charlie", content=emoji_content),
        ]
        result = duplicate_messages(messages, min_length=10, min_authors=2)
        assert len(result) == 0

    def test_excludes_url_only_messages(self, make_message):
        """URL-only duplicates should be excluded."""
        url_content = "https://example.com/very/long/path/to/something/important/file.html?param=value&another=thing"
        # Make it long enough
        long_url = url_content + "x" * 50
        # Actually, let's use just URL without extra chars
        pure_url = "https://example.com/" + "a" * 100  # Long URL
        messages = [
            make_message(id="1", author_id="u1", author_name="Alice", content=pure_url),
            make_message(id="2", author_id="u2", author_name="Bob", content=pure_url),
            make_message(id="3", author_id="u3", author_name="Charlie", content=pure_url),
        ]
        result = duplicate_messages(messages, min_length=10, min_authors=2)
        assert len(result) == 0

    def test_includes_text_with_emojis(self, make_message):
        """Messages with text AND emojis should be included."""
        content = "This is a meaningful message with some text " + "a" * 60 + " 😀"
        messages = [
            make_message(id="1", author_id="u1", author_name="Alice", content=content),
            make_message(id="2", author_id="u2", author_name="Bob", content=content),
            make_message(id="3", author_id="u3", author_name="Charlie", content=content),
        ]
        result = duplicate_messages(messages, min_length=10, min_authors=2)
        assert len(result) == 1
