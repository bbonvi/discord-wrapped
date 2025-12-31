"""Tests for social graph statistics."""
import pytest

from src.models import ExportData
from src.stats.social import (
    reply_pairs,
    reply_chains,
    mention_magnets,
    mention_snipers,
    mutual_admirers,
    ignored_messages,
)

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestReplyPairs:
    """Tests for reply_pairs stat - reply interactions between user pairs."""

    def test_returns_list_with_pair_stats(self, full_export: ExportData):
        result = reply_pairs(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("replier_id" in item for item in result)
        assert all("replied_to_id" in item for item in result)
        assert all("reply_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = reply_pairs(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["reply_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_charlie_most_replies(self, full_export: ExportData):
        """Diana replied to Charlie 3 times (msgs 9, 42, 53)."""
        result = reply_pairs(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        top = result[0]
        assert top["replier_id"] == "400"
        assert top["replied_to_id"] == "300"
        assert top["reply_count"] == 3

    def test_alice_bob_two_replies(self, full_export: ExportData):
        """Alice replied to Bob 2 times (msgs 3, 32)."""
        result = reply_pairs(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        alice_bob = next(
            r for r in result if r["replier_id"] == "100" and r["replied_to_id"] == "200"
        )
        assert alice_bob["reply_count"] == 2

    def test_excludes_self_replies(self, full_export: ExportData):
        """Diana self-replied (msg 25 to 24) - should not appear."""
        result = reply_pairs(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        self_replies = [r for r in result if r["replier_id"] == r["replied_to_id"]]
        assert len(self_replies) == 0

    def test_handles_empty_messages(self):
        result = reply_pairs([])
        assert result == []

    def test_threshold_filters_pairs(self, full_export: ExportData):
        """When qualified_authors is None/empty, no pairs should appear."""
        result = reply_pairs(full_export.messages, qualified_authors=set())
        assert result == []


class TestReplyChains:
    """Tests for reply_chains stat - longest reply chains from root messages."""

    def test_returns_list_with_chain_stats(self, full_export: ExportData):
        result = reply_chains(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("chain_length" in item for item in result)
        assert all("root_message_id" in item for item in result)
        assert all("root_author_id" in item for item in result)

    def test_sorted_descending_by_length(self, full_export: ExportData):
        result = reply_chains(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        lengths = [item["chain_length"] for item in result]
        assert lengths == sorted(lengths, reverse=True)

    def test_longest_chain_is_three(self, full_export: ExportData):
        """msg 50 → 52 → 53 forms chain of 3."""
        result = reply_chains(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        top = result[0]
        assert top["chain_length"] == 3
        assert top["root_message_id"] == "50"
        assert top["root_author_id"] == "100"  # alice

    def test_handles_empty_messages(self):
        result = reply_chains([])
        assert result == []


class TestMentionMagnets:
    """Tests for mention_magnets stat - mentions received."""

    def test_returns_list_with_mention_stats(self, full_export: ExportData):
        result = mention_magnets(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("mention_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = mention_magnets(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["mention_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_fixture_mentions(self, full_export: ExportData):
        """Fixture has mentions: bob(1), testbot(1), alice(1), diana(1), eve(1)."""
        result = mention_magnets(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        author_ids = {item["author_id"] for item in result}
        # All mentioned users should appear
        assert "200" in author_ids  # bob
        assert "100" in author_ids  # alice
        assert "400" in author_ids  # diana
        assert "500" in author_ids  # eve

    def test_handles_empty_messages(self):
        result = mention_magnets([])
        assert result == []

    def test_threshold_filters_results(self, full_export: ExportData):
        """Only qualified authors should appear."""
        result = mention_magnets(full_export.messages, qualified_authors={"100"})
        assert len(result) == 1
        assert result[0]["author_id"] == "100"


class TestMentionSnipers:
    """Tests for mention_snipers stat - mentions given."""

    def test_returns_list_with_mention_stats(self, full_export: ExportData):
        result = mention_snipers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("mention_count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = mention_snipers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["mention_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_charlie_most_mentions(self, full_export: ExportData):
        """Charlie gave 3 mentions (msg 13: testbot, msg 41: diana+eve)."""
        result = mention_snipers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        charlie = next(r for r in result if r["author_id"] == "300")
        assert charlie["mention_count"] == 3

    def test_handles_empty_messages(self):
        result = mention_snipers([])
        assert result == []


class TestMutualAdmirers:
    """Tests for mutual_admirers stat - bidirectional reply pairs."""

    def test_returns_list_with_pair_stats(self, full_export: ExportData):
        result = mutual_admirers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert all("user1_id" in item for item in result)
        assert all("user2_id" in item for item in result)
        assert all("total_replies" in item for item in result)

    def test_alice_bob_mutual(self, full_export: ExportData):
        """Alice→Bob (2) and Bob→Alice (1) = mutual with 3 total."""
        result = mutual_admirers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        # Find the alice-bob pair (order may vary)
        pair = next(
            (r for r in result if {"100", "200"} == {r["user1_id"], r["user2_id"]}),
            None
        )
        assert pair is not None
        assert pair["total_replies"] == 3

    def test_excludes_one_way_pairs(self, full_export: ExportData):
        """Diana→Charlie is not mutual (no charlie→diana)."""
        result = mutual_admirers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        diana_charlie = [
            r for r in result
            if {r["user1_id"], r["user2_id"]} == {"300", "400"}
        ]
        assert len(diana_charlie) == 0

    def test_handles_empty_messages(self):
        result = mutual_admirers([])
        assert result == []


class TestIgnoredMessages:
    """Tests for ignored_messages stat - messages with no reactions and no replies."""

    def test_returns_list_with_author_stats(self, full_export: ExportData):
        result = ignored_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("ignored_count" in item for item in result)
        assert all("total_messages" in item for item in result)
        assert all("ignored_ratio" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = ignored_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["ignored_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_ratio_calculation(self, full_export: ExportData):
        """Ratio should be ignored_count / total_messages."""
        result = ignored_messages(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        for item in result:
            expected_ratio = item["ignored_count"] / item["total_messages"]
            assert abs(item["ignored_ratio"] - expected_ratio) < 0.001

    def test_handles_empty_messages(self):
        result = ignored_messages([])
        assert result == []

    def test_threshold_filters_results(self, full_export: ExportData):
        """Only qualified authors should appear."""
        result = ignored_messages(full_export.messages, qualified_authors={"100"})
        assert len(result) == 1
        assert result[0]["author_id"] == "100"
