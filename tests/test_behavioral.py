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


class TestEmojiOnlyPosters:
    """Tests for emoji_only_posters stat - users who post emoji-only messages."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = emoji_only_posters(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("emoji_only_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = emoji_only_posters(full_export.messages)
        counts = [item["emoji_only_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_bob_has_emoji_only_message(self, full_export: ExportData):
        """Bob's msg 6 '😂😂😂' is emoji-only."""
        result = emoji_only_posters(full_export.messages)
        bob = next((item for item in result if item["author_id"] == "200"), None)
        assert bob is not None
        assert bob["emoji_only_count"] >= 1

    def test_text_with_emoji_shortcodes_not_counted(self, full_export: ExportData):
        """Diana's msg 24 ':custom_emoji:' is text, not emoji-only."""
        result = emoji_only_posters(full_export.messages)
        # Diana should not have emoji-only messages from shortcode text
        diana = next((item for item in result if item["author_id"] == "400"), None)
        # Diana shouldn't be in the list (no emoji-only messages)
        assert diana is None

    def test_handles_empty_messages(self):
        result = emoji_only_posters([])
        assert result == []


class TestOneWordResponders:
    """Tests for one_word_responders stat - users who post single-word messages."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = one_word_responders(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("one_word_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = one_word_responders(full_export.messages)
        counts = [item["one_word_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_top_one_word_responder(self, full_export: ExportData):
        """Diana has 'ok', 'Yes!', 'lol', 'Same!' = 4 one-word messages."""
        result = one_word_responders(full_export.messages)
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["one_word_count"] == 4

    def test_bob_has_three_one_word_messages(self, full_export: ExportData):
        """Bob has 'test', 'test', 'brb' = 3 one-word messages."""
        result = one_word_responders(full_export.messages)
        bob = next(item for item in result if item["author_id"] == "200")
        assert bob["one_word_count"] == 3

    def test_excludes_emoji_only_messages(self, full_export: ExportData):
        """Emoji-only messages like '😂😂😂' should not count as one-word."""
        result = one_word_responders(full_export.messages)
        # Bob's emoji-only message should not inflate his count
        bob = next(item for item in result if item["author_id"] == "200")
        # Bob has test, test, brb - NOT the emoji-only message
        assert bob["one_word_count"] == 3

    def test_handles_empty_messages(self):
        result = one_word_responders([])
        assert result == []


class TestEssayWriters:
    """Tests for essay_writers stat - users who write long messages (>50 words)."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = essay_writers(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("essay_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = essay_writers(full_export.messages)
        counts = [item["essay_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_is_essay_writer(self, full_export: ExportData):
        """Alice's msg 11 has >50 words."""
        result = essay_writers(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["essay_count"] == 1

    def test_handles_empty_messages(self):
        result = essay_writers([])
        assert result == []


class TestQuestionAskers:
    """Tests for question_askers stat - users who ask questions (messages ending with ?)."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = question_askers(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("question_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = question_askers(full_export.messages)
        counts = [item["question_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_three_question_askers(self, full_export: ExportData):
        """Bob, Alice, Charlie each ask 1 question."""
        result = question_askers(full_export.messages)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "200", "300"}

    def test_bob_asks_questions(self, full_export: ExportData):
        """Bob asks 2 questions: 'Does anyone know...?' (msg 10) and 'can you help?' (msg 31)."""
        result = question_askers(full_export.messages)
        bob = next(item for item in result if item["author_id"] == "200")
        assert bob["question_count"] == 2

    def test_handles_empty_messages(self):
        result = question_askers([])
        assert result == []


class TestCapslockEnthusiasts:
    """Tests for capslock_enthusiasts stat - users who SHOUT (>50% uppercase, >3 chars)."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = capslock_enthusiasts(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("capslock_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = capslock_enthusiasts(full_export.messages)
        counts = [item["capslock_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_charlie_is_capslock_enthusiast(self, full_export: ExportData):
        """Charlie's msg 8 'THIS IS SO EXCITING!!!' is all caps."""
        result = capslock_enthusiasts(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "300"
        assert result[0]["author_name"] == "charlie"
        assert result[0]["capslock_count"] == 1

    def test_short_caps_not_counted(self, full_export: ExportData):
        """Messages with <=3 letter characters should not count."""
        result = capslock_enthusiasts(full_export.messages)
        # Only charlie should appear with his long caps message
        assert len(result) == 1

    def test_handles_empty_messages(self):
        result = capslock_enthusiasts([])
        assert result == []


class TestGhostEditors:
    """Tests for ghost_editors stat - users with high edit ratios."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = ghost_editors(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("edited_count" in item for item in result)
        assert all("total_messages" in item for item in result)
        assert all("edit_ratio" in item for item in result)

    def test_sorted_descending_by_edit_ratio(self, full_export: ExportData):
        result = ghost_editors(full_export.messages)
        ratios = [item["edit_ratio"] for item in result]
        assert ratios == sorted(ratios, reverse=True)

    def test_alice_and_charlie_are_editors(self, full_export: ExportData):
        """Alice (msg 11) and Charlie (msg 4) edited messages."""
        result = ghost_editors(full_export.messages)
        assert len(result) == 2
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"100", "300"}

    def test_alice_edit_ratio(self, full_export: ExportData):
        """Alice: 1 edit / 9 total messages = ~11.1%."""
        result = ghost_editors(full_export.messages)
        alice = next(item for item in result if item["author_id"] == "100")
        assert alice["edited_count"] == 1
        assert alice["total_messages"] == 9
        assert 0.1 < alice["edit_ratio"] < 0.12

    def test_only_includes_users_with_edits(self, full_export: ExportData):
        """Users who never edited should not appear."""
        result = ghost_editors(full_export.messages)
        author_ids = {item["author_id"] for item in result}
        assert "200" not in author_ids  # bob never edited
        assert "400" not in author_ids  # diana never edited

    def test_handles_empty_messages(self):
        result = ghost_editors([])
        assert result == []


class TestLateEditors:
    """Tests for late_editors stat - users who edit messages >1 hour after posting."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = late_editors(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("late_edit_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = late_editors(full_export.messages)
        counts = [item["late_edit_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_has_late_edit(self, full_export: ExportData):
        """Alice's msg 11: posted 16:00, edited 18:30 = 2.5 hours later."""
        result = late_editors(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["late_edit_count"] == 1

    def test_charlie_quick_edit_not_counted(self, full_export: ExportData):
        """Charlie's msg 4: posted 10:00, edited 10:05 = 5 min (not late)."""
        result = late_editors(full_export.messages)
        # Charlie should not be in the list
        charlie = next((item for item in result if item["author_id"] == "300"), None)
        assert charlie is None

    def test_handles_empty_messages(self):
        result = late_editors([])
        assert result == []


class TestMonologueKings:
    """Tests for monologue_kings stat - users with longest consecutive message streaks."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = monologue_kings(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("max_streak" in item for item in result)

    def test_sorted_descending_by_streak(self, full_export: ExportData):
        result = monologue_kings(full_export.messages)
        streaks = [item["max_streak"] for item in result]
        assert streaks == sorted(streaks, reverse=True)

    def test_eve_is_monologue_king(self, full_export: ExportData):
        """Eve has 5 consecutive messages (msgs 26-30)."""
        result = monologue_kings(full_export.messages)
        assert result[0]["author_id"] == "500"
        assert result[0]["author_name"] == "eve"
        assert result[0]["max_streak"] == 5

    def test_all_users_have_at_least_one(self, full_export: ExportData):
        """Every user who posted has at least streak of 1."""
        result = monologue_kings(full_export.messages)
        assert all(item["max_streak"] >= 1 for item in result)

    def test_handles_empty_messages(self):
        result = monologue_kings([])
        assert result == []


class TestSelfRepliers:
    """Tests for self_repliers stat - users who reply to their own messages."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = self_repliers(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("self_reply_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = self_repliers(full_export.messages)
        counts = [item["self_reply_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_self_replier(self, full_export: ExportData):
        """Diana's msg 25 replies to msg 24 (her own message)."""
        result = self_repliers(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["self_reply_count"] == 1

    def test_normal_replies_not_counted(self, full_export: ExportData):
        """Alice replying to Bob (msg 3) should not count."""
        result = self_repliers(full_export.messages)
        alice = next((item for item in result if item["author_id"] == "100"), None)
        assert alice is None

    def test_handles_empty_messages(self):
        result = self_repliers([])
        assert result == []


class TestAttachmentOnlyPosts:
    """Tests for attachment_only_posts stat - messages with attachments but no text."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = attachment_only_posts(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("attachment_only_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = attachment_only_posts(full_export.messages)
        counts = [item["attachment_only_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_top_attachment_only_poster(self, full_export: ExportData):
        """Diana has 2 attachment-only posts (msgs 5, 34)."""
        result = attachment_only_posts(full_export.messages)
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["attachment_only_count"] == 2

    def test_eve_has_one_attachment_only_post(self, full_export: ExportData):
        """Eve has 1 attachment-only post (msg 12, the gif)."""
        result = attachment_only_posts(full_export.messages)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["attachment_only_count"] == 1

    def test_sticker_only_not_counted(self, full_export: ExportData):
        """Sticker-only messages (no attachments) should not count."""
        result = attachment_only_posts(full_export.messages)
        # Only 2 users have attachment-only posts
        assert len(result) == 2

    def test_handles_empty_messages(self):
        result = attachment_only_posts([])
        assert result == []
