"""Tests for emoji and reaction statistics."""
import pytest

from src.models import ExportData
from src.stats.emoji import (
    top_emojis_used,
    top_reaction_emojis,
    most_reacted_messages,
    reaction_kings,
    reaction_givers,
    custom_vs_unicode_ratio,
)


class TestTopEmojisUsed:
    """Tests for top_emojis_used stat - inline emoji usage ranking."""

    def test_returns_list_with_emoji_counts(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("emoji_code" in item for item in result)
        assert all("emoji_name" in item for item in result)
        assert all("count" in item for item in result)

    def test_counts_emojis_correctly(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages)
        # full.json has 8 inline emojis total
        total = sum(item["count"] for item in result)
        assert total == 8

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_joy_emoji_is_most_used(self, full_export: ExportData):
        """msg 6 has 3 joy (😂) emojis - highest count."""
        result = top_emojis_used(full_export.messages)
        assert result[0]["emoji_code"] == "😂"
        assert result[0]["emoji_name"] == "joy"
        assert result[0]["count"] == 3

    def test_includes_custom_emojis(self, full_export: ExportData):
        """msg 24 has custom_emoji and another_emoji."""
        result = top_emojis_used(full_export.messages)
        emoji_names = [item["emoji_name"] for item in result]
        assert "custom_emoji" in emoji_names
        assert "another_emoji" in emoji_names

    def test_marks_custom_vs_unicode(self, full_export: ExportData):
        """Each result should indicate if emoji is custom (has id)."""
        result = top_emojis_used(full_export.messages)
        assert all("is_custom" in item for item in result)
        # joy is unicode (no id)
        joy = next(item for item in result if item["emoji_name"] == "joy")
        assert joy["is_custom"] is False
        # custom_emoji has id
        custom = next(item for item in result if item["emoji_name"] == "custom_emoji")
        assert custom["is_custom"] is True

    def test_handles_empty_messages(self):
        result = top_emojis_used([])
        assert result == []


class TestTopReactionEmojis:
    """Tests for top_reaction_emojis stat - reaction emoji ranking."""

    def test_returns_list_with_emoji_counts(self, full_export: ExportData):
        result = top_reaction_emojis(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("emoji_code" in item for item in result)
        assert all("count" in item for item in result)

    def test_total_reaction_count(self, full_export: ExportData):
        """Total reactions should be 19 (5+2+3+2+4+3)."""
        result = top_reaction_emojis(full_export.messages)
        total = sum(item["count"] for item in result)
        assert total == 19

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = top_reaction_emojis(full_export.messages)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_thumbs_up_is_most_used_reaction(self, full_export: ExportData):
        """msg 1 has 👍 with count=5 - highest."""
        result = top_reaction_emojis(full_export.messages)
        assert result[0]["emoji_code"] == "👍"
        assert result[0]["count"] == 5

    def test_includes_custom_reaction_emojis(self, full_export: ExportData):
        """msg 4 has custom_emoji reaction."""
        result = top_reaction_emojis(full_export.messages)
        emoji_codes = [item["emoji_code"] for item in result]
        assert "custom_emoji" in emoji_codes

    def test_handles_empty_messages(self):
        result = top_reaction_emojis([])
        assert result == []


class TestMostReactedMessages:
    """Tests for most_reacted_messages stat - messages ranked by reaction count."""

    def test_returns_list_with_message_info(self, full_export: ExportData):
        result = most_reacted_messages(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("message_id" in item for item in result)
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reaction_count" in item for item in result)
        assert all("content_preview" in item for item in result)

    def test_sorted_descending_by_reaction_count(self, full_export: ExportData):
        result = most_reacted_messages(full_export.messages)
        counts = [item["reaction_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_correct_top_reacted_message(self, full_export: ExportData):
        """msg 1 has 5 reactions - highest."""
        result = most_reacted_messages(full_export.messages)
        assert result[0]["message_id"] == "1"
        assert result[0]["reaction_count"] == 5
        assert result[0]["author_id"] == "100"

    def test_only_includes_messages_with_reactions(self, full_export: ExportData):
        """Should only include messages that have reactions."""
        result = most_reacted_messages(full_export.messages)
        assert all(item["reaction_count"] > 0 for item in result)
        # 6 messages have reactions in full.json
        assert len(result) == 6

    def test_content_preview_truncated(self, full_export: ExportData):
        """Content preview should be truncated at 50 chars."""
        result = most_reacted_messages(full_export.messages)
        for item in result:
            assert len(item["content_preview"]) <= 50

    def test_handles_empty_messages(self):
        result = most_reacted_messages([])
        assert result == []


class TestReactionKings:
    """Tests for reaction_kings stat - users ranked by received reactions."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = reaction_kings(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reaction_count" in item for item in result)

    def test_sorted_descending_by_reaction_count(self, full_export: ExportData):
        result = reaction_kings(full_export.messages)
        counts = [item["reaction_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_is_reaction_king(self, full_export: ExportData):
        """Alice's messages received 14 reactions total (5+2+4+3)."""
        result = reaction_kings(full_export.messages)
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["reaction_count"] == 14

    def test_eve_received_reactions_from_link_share(self, full_export: ExportData):
        """Eve's msg 7 (youtube link) got 3 reactions."""
        result = reaction_kings(full_export.messages)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["reaction_count"] == 3

    def test_charlie_received_reactions_from_image(self, full_export: ExportData):
        """Charlie's msg 4 (image) got 2 reactions."""
        result = reaction_kings(full_export.messages)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["reaction_count"] == 2

    def test_only_includes_authors_who_received_reactions(self, full_export: ExportData):
        """Should exclude authors whose messages got 0 reactions."""
        result = reaction_kings(full_export.messages)
        # Only alice, eve, charlie got reactions on their messages
        assert len(result) == 3

    def test_handles_empty_messages(self):
        result = reaction_kings([])
        assert result == []


class TestReactionGivers:
    """Tests for reaction_givers stat - users ranked by reactions given."""

    def test_returns_list_with_user_counts(self, full_export: ExportData):
        result = reaction_givers(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reactions_given" in item for item in result)

    def test_sorted_descending_by_reactions_given(self, full_export: ExportData):
        result = reaction_givers(full_export.messages)
        counts = [item["reactions_given"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_bob_is_top_reaction_giver(self, full_export: ExportData):
        """Bob reacted to 6 different messages."""
        result = reaction_givers(full_export.messages)
        assert result[0]["author_id"] == "200"
        assert result[0]["author_name"] == "bob"
        assert result[0]["reactions_given"] == 6

    def test_charlie_is_second_reaction_giver(self, full_export: ExportData):
        """Charlie reacted to 5 messages."""
        result = reaction_givers(full_export.messages)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["reactions_given"] == 5

    def test_includes_bot_reactions(self, full_export: ExportData):
        """testbot reacted to msg 1."""
        result = reaction_givers(full_export.messages)
        bot = next((item for item in result if item["author_id"] == "600"), None)
        assert bot is not None
        assert bot["reactions_given"] == 1

    def test_handles_empty_messages(self):
        result = reaction_givers([])
        assert result == []


class TestCustomVsUnicodeRatio:
    """Tests for custom_vs_unicode_ratio stat - proportion of custom emojis."""

    def test_returns_dict_with_counts_and_ratio(self, full_export: ExportData):
        result = custom_vs_unicode_ratio(full_export.messages)
        assert isinstance(result, dict)
        assert "custom_count" in result
        assert "unicode_count" in result
        assert "total" in result
        assert "custom_ratio" in result

    def test_correct_unicode_count(self, full_export: ExportData):
        """Unicode emojis: wave, smile, joy x3, game_die = 6."""
        result = custom_vs_unicode_ratio(full_export.messages)
        assert result["unicode_count"] == 6

    def test_correct_custom_count(self, full_export: ExportData):
        """Custom emojis: custom_emoji, another_emoji = 2."""
        result = custom_vs_unicode_ratio(full_export.messages)
        assert result["custom_count"] == 2

    def test_total_matches_sum(self, full_export: ExportData):
        result = custom_vs_unicode_ratio(full_export.messages)
        assert result["total"] == result["custom_count"] + result["unicode_count"]
        assert result["total"] == 8

    def test_ratio_is_correct(self, full_export: ExportData):
        """custom_ratio = 2/8 = 0.25."""
        result = custom_vs_unicode_ratio(full_export.messages)
        assert result["custom_ratio"] == pytest.approx(0.25, rel=1e-2)

    def test_handles_empty_messages(self):
        result = custom_vs_unicode_ratio([])
        assert result["custom_count"] == 0
        assert result["unicode_count"] == 0
        assert result["total"] == 0
        assert result["custom_ratio"] == 0.0
