"""Tests for behavioral patterns statistics."""
import pytest

from src.models import ExportData
from src.stats.behavioral import (
    emoji_only_posters,
    one_word_responders,
    essay_writers,
    question_askers,
    capslock_enthusiasts,
    ghost_editors,
    late_editors,
    monologue_kings,
    self_repliers,
    attachment_only_posts,
)
from src.thresholds import MIN_BEHAVIOR_INSTANCES

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestEmojiOnlyPosters:
    """Tests for emoji_only_posters stat - users who post emoji-only messages.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) emoji-only messages.
    """

    def test_returns_list(self, full_export: ExportData):
        result = emoji_only_posters(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = emoji_only_posters(full_export.messages)
        # Fixture has Bob with 1 emoji-only message, below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "emoji_only_count" in item

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = emoji_only_posters(full_export.messages)
        if len(result) > 1:
            counts = [item["emoji_only_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_handles_empty_messages(self):
        result = emoji_only_posters([])
        assert result == []


class TestOneWordResponders:
    """Tests for one_word_responders stat - users who post single-word messages."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = one_word_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("one_word_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = one_word_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["one_word_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_top_one_word_responder(self, full_export: ExportData):
        """Diana has 'ok', 'Yes!', 'lol', 'Same!' = 4 one-word messages."""
        result = one_word_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["one_word_count"] == 4

    def test_bob_has_three_one_word_messages(self, full_export: ExportData):
        """Bob has 'test', 'test', 'brb' = 3 one-word messages."""
        result = one_word_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        bob = next(item for item in result if item["author_id"] == "200")
        assert bob["one_word_count"] == 3

    def test_excludes_emoji_only_messages(self, full_export: ExportData):
        """Emoji-only messages like '😂😂😂' should not count as one-word."""
        result = one_word_responders(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # Bob's emoji-only message should not inflate his count
        bob = next(item for item in result if item["author_id"] == "200")
        # Bob has test, test, brb - NOT the emoji-only message
        assert bob["one_word_count"] == 3

    def test_handles_empty_messages(self):
        result = one_word_responders([])
        assert result == []


class TestEssayWriters:
    """Tests for essay_writers stat - users who write long messages (>50 words).

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) essays.
    """

    def test_returns_list(self, full_export: ExportData):
        result = essay_writers(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = essay_writers(full_export.messages)
        # Fixture has Alice with 1 essay, below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "essay_count" in item

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = essay_writers(full_export.messages)
        if len(result) > 1:
            counts = [item["essay_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_handles_empty_messages(self):
        result = essay_writers([])
        assert result == []


class TestQuestionAskers:
    """Tests for question_askers stat - users who ask questions (messages ending with ?)."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = question_askers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("question_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = question_askers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["question_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_three_question_askers(self, full_export: ExportData):
        """Bob, Alice, Charlie each ask 1 question."""
        result = question_askers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "200", "300"}

    def test_bob_asks_questions(self, full_export: ExportData):
        """Bob asks 2 questions: 'Does anyone know...?' (msg 10) and 'can you help?' (msg 31)."""
        result = question_askers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        bob = next(item for item in result if item["author_id"] == "200")
        assert bob["question_count"] == 2

    def test_handles_empty_messages(self):
        result = question_askers([])
        assert result == []


class TestCapslockEnthusiasts:
    """Tests for capslock_enthusiasts stat - users who SHOUT (>50% uppercase, >3 chars)."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = capslock_enthusiasts(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("capslock_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = capslock_enthusiasts(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["capslock_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_charlie_is_capslock_enthusiast(self, full_export: ExportData):
        """Charlie's msg 8 'THIS IS SO EXCITING!!!' is all caps."""
        result = capslock_enthusiasts(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 1
        assert result[0]["author_id"] == "300"
        assert result[0]["author_name"] == "charlie"
        assert result[0]["capslock_count"] == 1

    def test_short_caps_not_counted(self, full_export: ExportData):
        """Messages with <=3 letter characters should not count."""
        result = capslock_enthusiasts(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # Only charlie should appear with his long caps message
        assert len(result) == 1

    def test_handles_empty_messages(self):
        result = capslock_enthusiasts([])
        assert result == []


class TestGhostEditors:
    """Tests for ghost_editors stat - users with high edit ratios."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = ghost_editors(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("edited_count" in item for item in result)
        assert all("total_messages" in item for item in result)
        assert all("edit_ratio" in item for item in result)

    def test_sorted_descending_by_edit_ratio(self, full_export: ExportData):
        result = ghost_editors(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        ratios = [item["edit_ratio"] for item in result]
        assert ratios == sorted(ratios, reverse=True)

    def test_alice_and_charlie_are_editors(self, full_export: ExportData):
        """Alice (msg 11) and Charlie (msg 4) edited messages."""
        result = ghost_editors(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 2
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "300"}

    def test_alice_edit_ratio(self, full_export: ExportData):
        """Alice: 1 edit / 9 total messages = ~11.1%."""
        result = ghost_editors(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["edited_count"] == 1
        assert alice["total_messages"] == 9
        assert 0.1 < alice["edit_ratio"] < 0.12

    def test_only_includes_users_with_edits(self, full_export: ExportData):
        """Users who never edited should not appear."""
        result = ghost_editors(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        author_ids = {item["author_id"] for item in result}
        assert "200" not in author_ids  # bob never edited
        assert "400" not in author_ids  # diana never edited

    def test_handles_empty_messages(self):
        result = ghost_editors([])
        assert result == []


class TestLateEditors:
    """Tests for late_editors stat - users who edit messages >1 hour after posting.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) late edits.
    """

    def test_returns_list(self, full_export: ExportData):
        result = late_editors(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = late_editors(full_export.messages)
        # Fixture has Alice with 1 late edit, below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "late_edit_count" in item

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = late_editors(full_export.messages)
        if len(result) > 1:
            counts = [item["late_edit_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_handles_empty_messages(self):
        result = late_editors([])
        assert result == []


class TestMonologueKings:
    """Tests for monologue_kings stat - users with longest consecutive message streaks."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = monologue_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("max_streak" in item for item in result)

    def test_sorted_descending_by_streak(self, full_export: ExportData):
        result = monologue_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        streaks = [item["max_streak"] for item in result]
        assert streaks == sorted(streaks, reverse=True)

    def test_eve_is_monologue_king(self, full_export: ExportData):
        """Eve has 5 consecutive messages (msgs 26-30)."""
        result = monologue_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "500"
        assert result[0]["author_name"] == "eve"
        assert result[0]["max_streak"] == 5

    def test_all_users_have_at_least_one(self, full_export: ExportData):
        """Every user who posted has at least streak of 1."""
        result = monologue_kings(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert all(item["max_streak"] >= 1 for item in result)

    def test_handles_empty_messages(self):
        result = monologue_kings([])
        assert result == []


class TestSelfRepliers:
    """Tests for self_repliers stat - users who reply to their own messages.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) self-replies.
    """

    def test_returns_list(self, full_export: ExportData):
        result = self_repliers(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = self_repliers(full_export.messages)
        # Fixture has Diana with 1 self-reply, below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "self_reply_count" in item

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = self_repliers(full_export.messages)
        if len(result) > 1:
            counts = [item["self_reply_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_handles_empty_messages(self):
        result = self_repliers([])
        assert result == []


class TestAttachmentOnlyPosts:
    """Tests for attachment_only_posts stat - messages with attachments but no text.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) attachment-only posts.
    """

    def test_returns_list(self, full_export: ExportData):
        result = attachment_only_posts(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = attachment_only_posts(full_export.messages)
        # Fixture has Diana with 2, Eve with 1 - both below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "attachment_only_count" in item

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = attachment_only_posts(full_export.messages)
        if len(result) > 1:
            counts = [item["attachment_only_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_handles_empty_messages(self):
        result = attachment_only_posts([])
        assert result == []


class TestBehavioralThresholdFiltering:
    """Tests for activity threshold filtering in behavioral stats.

    Regular stats (≥200 msgs): use qualified_authors parameter
    Rare behavior stats (≥3 instances): use MIN_BEHAVIOR_INSTANCES filter
    """

    # === Regular stats (qualified_authors parameter) ===

    def test_one_word_responders_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in one-word responder results."""
        qualified = {"400"}  # diana only (has 4 one-word messages)
        result = one_word_responders(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "400"

    def test_one_word_responders_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means empty results."""
        result = one_word_responders(full_export.messages, qualified_authors=set())
        assert result == []

    def test_one_word_responders_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = one_word_responders(full_export.messages, qualified_authors=None)
        assert result == []

    def test_question_askers_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in question asker results."""
        qualified = {"200"}  # bob only (has 2 questions)
        result = question_askers(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "200"

    def test_question_askers_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = question_askers(full_export.messages, qualified_authors=None)
        assert result == []

    def test_capslock_enthusiasts_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in capslock enthusiast results."""
        qualified = {"300"}  # charlie only (has 1 capslock message)
        result = capslock_enthusiasts(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "300"

    def test_capslock_enthusiasts_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = capslock_enthusiasts(full_export.messages, qualified_authors=None)
        assert result == []

    def test_ghost_editors_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in ghost editor results."""
        qualified = {"100"}  # alice only (has 1 edit)
        result = ghost_editors(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "100"

    def test_ghost_editors_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = ghost_editors(full_export.messages, qualified_authors=None)
        assert result == []

    def test_monologue_kings_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in monologue king results."""
        qualified = {"500"}  # eve only (has 5-message streak)
        result = monologue_kings(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "500"

    def test_monologue_kings_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = monologue_kings(full_export.messages, qualified_authors=None)
        assert result == []

    # === Rare behavior stats (MIN_BEHAVIOR_INSTANCES filter) ===

    def test_emoji_only_posters_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 emoji-only messages are excluded."""
        result = emoji_only_posters(full_export.messages)
        # Bob has 1 emoji-only message, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_emoji_only_posters_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES emoji-only messages."""
        result = emoji_only_posters(full_export.messages)
        for item in result:
            assert item["emoji_only_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_essay_writers_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 essays are excluded."""
        result = essay_writers(full_export.messages)
        # Alice has 1 essay, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_essay_writers_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES essays."""
        result = essay_writers(full_export.messages)
        for item in result:
            assert item["essay_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_late_editors_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 late edits are excluded."""
        result = late_editors(full_export.messages)
        # Alice has 1 late edit, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_late_editors_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES late edits."""
        result = late_editors(full_export.messages)
        for item in result:
            assert item["late_edit_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_self_repliers_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 self-replies are excluded."""
        result = self_repliers(full_export.messages)
        # Diana has 1 self-reply, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_self_repliers_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES self-replies."""
        result = self_repliers(full_export.messages)
        for item in result:
            assert item["self_reply_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_attachment_only_posts_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 attachment-only posts are excluded."""
        result = attachment_only_posts(full_export.messages)
        # Diana has 2 attachment-only posts, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_attachment_only_posts_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES attachment-only posts."""
        result = attachment_only_posts(full_export.messages)
        for item in result:
            assert item["attachment_only_count"] >= MIN_BEHAVIOR_INSTANCES
