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

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestTopEmojisUsed:
    """Tests for top_emojis_used stat - inline emoji usage ranking."""

    def test_returns_list_with_emoji_counts(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("emoji_code" in item for item in result)
        assert all("emoji_name" in item for item in result)
        assert all("count" in item for item in result)

    def test_counts_emojis_correctly(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # full.json has 8 inline emojis total
        total = sum(item["count"] for item in result)
        assert total == 8

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_joy_emoji_is_most_used(self, full_export: ExportData):
        """msg 6 has 3 joy (😂) emojis - highest count."""
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["emoji_code"] == "😂"
        assert result[0]["emoji_name"] == "joy"
        assert result[0]["count"] == 3

    def test_includes_custom_emojis(self, full_export: ExportData):
        """msg 24 has custom_emoji and another_emoji."""
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        emoji_names = [item["emoji_name"] for item in result]
        assert "custom_emoji" in emoji_names
        assert "another_emoji" in emoji_names

    def test_marks_custom_vs_unicode(self, full_export: ExportData):
        """Each result should indicate if emoji is custom (has id)."""
        result = top_emojis_used(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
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
        result = top_reaction_emojis(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("emoji_code" in item for item in result)
        assert all("count" in item for item in result)

    def test_total_reaction_count(self, full_export: ExportData):
        """Total reactions should be 19 (5+2+3+2+4+3)."""
        result = top_reaction_emojis(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        total = sum(item["count"] for item in result)
        assert total == 19

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = top_reaction_emojis(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_thumbs_up_is_most_used_reaction(self, full_export: ExportData):
        """msg 1 has 👍 with count=5 - highest."""
        result = top_reaction_emojis(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["emoji_code"] == "👍"
        assert result[0]["count"] == 5

    def test_includes_custom_reaction_emojis(self, full_export: ExportData):
        """msg 4 has custom_emoji reaction."""
        result = top_reaction_emojis(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        emoji_codes = [item["emoji_code"] for item in result]
        assert "custom_emoji" in emoji_codes

    def test_handles_empty_messages(self):
        result = top_reaction_emojis([])
        assert result == []


class TestMostReactedMessages:
    """Tests for most_reacted_messages stat - messages ranked by reaction count."""

    def test_returns_list_with_message_info(self, full_export: ExportData):
        result = most_reacted_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("message_id" in item for item in result)
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reaction_count" in item for item in result)
        assert all("content_preview" in item for item in result)

    def test_sorted_descending_by_reaction_count(self, full_export: ExportData):
        result = most_reacted_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["reaction_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_correct_top_reacted_message(self, full_export: ExportData):
        """msg 1 has 5 reactions - highest."""
        result = most_reacted_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["message_id"] == "1"
        assert result[0]["reaction_count"] == 5
        assert result[0]["author_id"] == "100"

    def test_only_includes_messages_with_reactions(self, full_export: ExportData):
        """Should only include messages that have reactions."""
        result = most_reacted_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert all(item["reaction_count"] > 0 for item in result)
        # 6 messages have reactions in full.json
        assert len(result) == 6

    def test_content_preview_truncated(self, full_export: ExportData):
        """Content preview should be truncated at 50 chars."""
        result = most_reacted_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        for item in result:
            assert len(item["content_preview"]) <= 50

    def test_handles_empty_messages(self):
        result = most_reacted_messages([])
        assert result == []


class TestReactionKings:
    """Tests for reaction_kings stat - users ranked by received reactions."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reaction_count" in item for item in result)

    def test_sorted_descending_by_reaction_count(self, full_export: ExportData):
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["reaction_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_is_reaction_king(self, full_export: ExportData):
        """Alice's messages received 14 reactions total (5+2+4+3)."""
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["reaction_count"] == 14

    def test_eve_received_reactions_from_link_share(self, full_export: ExportData):
        """Eve's msg 7 (youtube link) got 3 reactions."""
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["reaction_count"] == 3

    def test_charlie_received_reactions_from_image(self, full_export: ExportData):
        """Charlie's msg 4 (image) got 2 reactions."""
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["reaction_count"] == 2

    def test_only_includes_authors_who_received_reactions(self, full_export: ExportData):
        """Should exclude authors whose messages got 0 reactions."""
        result = reaction_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # Only alice, eve, charlie got reactions on their messages
        assert len(result) == 3

    def test_handles_empty_messages(self):
        result = reaction_kings([])
        assert result == []


class TestReactionGivers:
    """Tests for reaction_givers stat - users ranked by reactions given."""

    def test_returns_list_with_user_counts(self, full_export: ExportData):
        result = reaction_givers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("reactions_given" in item for item in result)

    def test_sorted_descending_by_reactions_given(self, full_export: ExportData):
        result = reaction_givers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["reactions_given"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_bob_is_top_reaction_giver(self, full_export: ExportData):
        """Bob reacted to 6 different messages."""
        result = reaction_givers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "200"
        assert result[0]["author_name"] == "bob"
        assert result[0]["reactions_given"] == 6

    def test_charlie_is_second_reaction_giver(self, full_export: ExportData):
        """Charlie reacted to 5 messages."""
        result = reaction_givers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["reactions_given"] == 5

    def test_includes_bot_reactions(self, full_export: ExportData):
        """testbot reacted to msg 1."""
        result = reaction_givers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        bot = next((item for item in result if item["author_id"] == "600"), None)
        assert bot is not None
        assert bot["reactions_given"] == 1

    def test_handles_empty_messages(self):
        result = reaction_givers([])
        assert result == []


class TestCustomVsUnicodeRatio:
    """Tests for custom_vs_unicode_ratio stat - proportion of custom emojis."""

    def test_returns_dict_with_counts_and_ratio(self, full_export: ExportData):
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "custom_count" in result
        assert "unicode_count" in result
        assert "total" in result
        assert "custom_ratio" in result

    def test_correct_unicode_count(self, full_export: ExportData):
        """Unicode emojis: wave, smile, joy x3, game_die = 6."""
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["unicode_count"] == 6

    def test_correct_custom_count(self, full_export: ExportData):
        """Custom emojis: custom_emoji, another_emoji = 2."""
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["custom_count"] == 2

    def test_total_matches_sum(self, full_export: ExportData):
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["total"] == result["custom_count"] + result["unicode_count"]
        assert result["total"] == 8

    def test_ratio_is_correct(self, full_export: ExportData):
        """custom_ratio = 2/8 = 0.25."""
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["custom_ratio"] == pytest.approx(0.25, rel=1e-2)

    def test_handles_empty_messages(self):
        result = custom_vs_unicode_ratio([])
        assert result["custom_count"] == 0
        assert result["unicode_count"] == 0
        assert result["total"] == 0
        assert result["custom_ratio"] == 0.0


class TestEmojiThresholdFiltering:
    """Tests for activity threshold filtering in emoji stats."""

    def test_top_emojis_excludes_non_qualified_authors(self, full_export: ExportData):
        """Only emojis from qualified authors' messages are counted."""
        # msg 2: bob (200) has wave, smile
        # msg 6: bob (200) has joy x3
        # msg 24: diana (400) has custom_emoji, another_emoji
        qualified = {"200"}  # bob only
        result = top_emojis_used(full_export.messages, qualified_authors=qualified)
        # Should only have emojis from bob's messages
        total = sum(item["count"] for item in result)
        # Bob has: msg 2 (wave, smile), msg 6 (joy x3) = 5 emojis
        assert total == 5

    def test_top_emojis_with_none_qualified_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = top_emojis_used(full_export.messages, qualified_authors=None)
        assert result == []

    def test_top_reaction_emojis_excludes_non_qualified_authors(self, full_export: ExportData):
        """Only reactions on qualified authors' messages are counted."""
        qualified = {"100"}  # alice only
        result = top_reaction_emojis(full_export.messages, qualified_authors=qualified)
        # Alice's messages (1, 2, 8, 12) have reactions:
        # msg 1: 👍 count=5
        # msg 2: 😂 count=2
        # msg 8: 🔥 count=4
        # msg 12: ❤️ count=3
        total = sum(item["count"] for item in result)
        assert total == 14

    def test_most_reacted_messages_filters_by_qualified_authors(self, full_export: ExportData):
        """Only messages from qualified authors appear in results."""
        qualified = {"100", "300"}  # alice, charlie
        result = most_reacted_messages(full_export.messages, qualified_authors=qualified)
        author_ids = {item["author_id"] for item in result}
        assert author_ids <= {"100", "300"}

    def test_most_reacted_messages_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means no messages."""
        result = most_reacted_messages(full_export.messages, qualified_authors=set())
        assert result == []

    def test_reaction_kings_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in reaction kings results."""
        qualified = {"100"}  # alice only
        result = reaction_kings(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "100"
        assert result[0]["reaction_count"] == 14

    def test_reaction_kings_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means empty results."""
        result = reaction_kings(full_export.messages, qualified_authors=set())
        assert result == []

    def test_reaction_givers_filters_by_qualified_authors(self, full_export: ExportData):
        """Only qualified authors appear in reaction givers results."""
        qualified = {"200", "300"}  # bob, charlie
        result = reaction_givers(full_export.messages, qualified_authors=qualified)
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"200", "300"}

    def test_reaction_givers_with_none_qualified_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = reaction_givers(full_export.messages, qualified_authors=None)
        assert result == []

    def test_custom_vs_unicode_ratio_excludes_non_qualified_authors(self, full_export: ExportData):
        """Only emojis from qualified authors are counted in ratio."""
        qualified = {"200"}  # bob only
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=qualified)
        # Bob has: wave, smile (unicode), joy x3 (unicode) = 5 unicode, 0 custom
        assert result["unicode_count"] == 5
        assert result["custom_count"] == 0
        assert result["custom_ratio"] == 0.0

    def test_custom_vs_unicode_ratio_with_empty_qualified_returns_zeros(self, full_export: ExportData):
        """Empty qualified set means no emojis counted."""
        result = custom_vs_unicode_ratio(full_export.messages, qualified_authors=set())
        assert result["total"] == 0
        assert result["custom_ratio"] == 0.0
