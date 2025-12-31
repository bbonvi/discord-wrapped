"""Tests for content types statistics."""
import pytest

from src.models import ExportData
from src.stats.content import (
    top_attachment_posters,
    attachment_breakdown,
    gif_posters,
    sticker_enthusiasts,
    link_sharers,
    link_domain_breakdown,
    pinned_authors,
)
from src.thresholds import MIN_BEHAVIOR_INSTANCES

# All author IDs in full.json fixture (for tests that need all users qualified)
ALL_FIXTURE_AUTHORS = {"100", "200", "300", "400", "500", "600"}


class TestTopAttachmentPosters:
    """Tests for top_attachment_posters stat - users ranked by attachment count."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = top_attachment_posters(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("attachment_count" in item for item in result)

    def test_sorted_descending_by_attachment_count(self, full_export: ExportData):
        result = top_attachment_posters(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["attachment_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_top_attachment_poster(self, full_export: ExportData):
        """Diana has 2 attachments (video in msg 5, pdf in msg 34)."""
        result = top_attachment_posters(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["attachment_count"] == 2

    def test_total_attachments_correct(self, full_export: ExportData):
        """4 total attachments in full.json."""
        result = top_attachment_posters(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        total = sum(item["attachment_count"] for item in result)
        assert total == 4

    def test_only_includes_users_with_attachments(self, full_export: ExportData):
        """Only diana, charlie, eve have attachments."""
        result = top_attachment_posters(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"300", "400", "500"}

    def test_handles_empty_messages(self):
        result = top_attachment_posters([])
        assert result == []


class TestAttachmentBreakdown:
    """Tests for attachment_breakdown stat - attachment categorization."""

    def test_returns_dict_with_categories(self, full_export: ExportData):
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, dict)
        assert "image" in result
        assert "video" in result
        assert "gif" in result
        assert "other" in result
        assert "total" in result

    def test_image_count_correct(self, full_export: ExportData):
        """1 image (charlie's png in msg 4)."""
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["image"] == 1

    def test_video_count_correct(self, full_export: ExportData):
        """1 video (diana's mp4 in msg 5)."""
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["video"] == 1

    def test_gif_count_correct(self, full_export: ExportData):
        """1 gif (eve's gif in msg 12)."""
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["gif"] == 1

    def test_other_count_correct(self, full_export: ExportData):
        """1 other (diana's pdf in msg 34)."""
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["other"] == 1

    def test_total_matches_sum(self, full_export: ExportData):
        result = attachment_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert result["total"] == result["image"] + result["video"] + result["gif"] + result["other"]
        assert result["total"] == 4

    def test_handles_empty_messages(self):
        result = attachment_breakdown([])
        assert result["image"] == 0
        assert result["video"] == 0
        assert result["gif"] == 0
        assert result["other"] == 0
        assert result["total"] == 0


class TestGifPosters:
    """Tests for gif_posters stat - users ranked by gif attachments.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) gifs.
    """

    def test_returns_list(self, full_export: ExportData):
        result = gif_posters(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = gif_posters(full_export.messages)
        # Fixture has eve with 1 gif, below threshold
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "gif_count" in item

    def test_sorted_descending_by_gif_count(self, full_export: ExportData):
        result = gif_posters(full_export.messages)
        if len(result) > 1:
            counts = [item["gif_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 gifs are excluded (eve has only 1)."""
        result = gif_posters(full_export.messages)
        # Eve has 1 gif, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES gifs."""
        result = gif_posters(full_export.messages)
        for item in result:
            assert item["gif_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_handles_empty_messages(self):
        result = gif_posters([])
        assert result == []


class TestStickerEnthusiasts:
    """Tests for sticker_enthusiasts stat - users ranked by sticker usage.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) stickers.
    """

    def test_returns_list(self, full_export: ExportData):
        result = sticker_enthusiasts(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = sticker_enthusiasts(full_export.messages)
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "sticker_count" in item

    def test_sorted_descending_by_sticker_count(self, full_export: ExportData):
        result = sticker_enthusiasts(full_export.messages)
        if len(result) > 1:
            counts = [item["sticker_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 stickers are excluded (eve has 2, charlie has 1)."""
        result = sticker_enthusiasts(full_export.messages)
        # Eve has 2, Charlie has 1 - both below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES stickers."""
        result = sticker_enthusiasts(full_export.messages)
        for item in result:
            assert item["sticker_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_handles_empty_messages(self):
        result = sticker_enthusiasts([])
        assert result == []


class TestLinkSharers:
    """Tests for link_sharers stat - users ranked by link count."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = link_sharers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("link_count" in item for item in result)

    def test_sorted_descending_by_link_count(self, full_export: ExportData):
        result = link_sharers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["link_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_three_link_sharers(self, full_export: ExportData):
        """Eve (youtube), bob (twitter), charlie (github) each shared 1 link."""
        result = link_sharers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3
        # All have 1 link each
        assert all(item["link_count"] == 1 for item in result)

    def test_detects_url_in_content(self, full_export: ExportData):
        """Charlie's github link (msg 33) has URL in content, no embed."""
        result = link_sharers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["link_count"] == 1

    def test_detects_embeds(self, full_export: ExportData):
        """Eve's youtube link (msg 7) has embed."""
        result = link_sharers(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["link_count"] == 1

    def test_handles_empty_messages(self):
        result = link_sharers([])
        assert result == []


class TestLinkDomainBreakdown:
    """Tests for link_domain_breakdown stat - domain frequency."""

    def test_returns_list_with_domain_counts(self, full_export: ExportData):
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("domain" in item for item in result)
        assert all("count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_youtube_domain_present(self, full_export: ExportData):
        """youtube.com from msg 7."""
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        domains = [item["domain"] for item in result]
        assert any("youtube" in d for d in domains)

    def test_twitter_domain_present(self, full_export: ExportData):
        """twitter.com from msg 17."""
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        domains = [item["domain"] for item in result]
        assert any("twitter" in d for d in domains)

    def test_github_domain_present(self, full_export: ExportData):
        """github.com from msg 33."""
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        domains = [item["domain"] for item in result]
        assert any("github" in d for d in domains)

    def test_three_unique_domains(self, full_export: ExportData):
        """3 unique domains in full.json."""
        result = link_domain_breakdown(full_export.messages, qualified_authors=ALL_FIXTURE_AUTHORS)
        assert len(result) == 3

    def test_handles_empty_messages(self):
        result = link_domain_breakdown([])
        assert result == []


class TestPinnedAuthors:
    """Tests for pinned_authors stat - users ranked by pinned message count.

    This is a rare behavior stat requiring MIN_BEHAVIOR_INSTANCES (3) pinned messages.
    """

    def test_returns_list(self, full_export: ExportData):
        result = pinned_authors(full_export.messages)
        assert isinstance(result, list)

    def test_result_structure(self, full_export: ExportData):
        """Results have expected fields (though fixture may return empty)."""
        result = pinned_authors(full_export.messages)
        for item in result:
            assert "author_id" in item
            assert "author_name" in item
            assert "pinned_count" in item

    def test_sorted_descending_by_pinned_count(self, full_export: ExportData):
        result = pinned_authors(full_export.messages)
        if len(result) > 1:
            counts = [item["pinned_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_requires_minimum_instances(self, full_export: ExportData):
        """Users with <3 pinned messages are excluded (alice has only 2)."""
        result = pinned_authors(full_export.messages)
        # Alice has 2 pinned, below MIN_BEHAVIOR_INSTANCES=3
        assert len(result) == 0

    def test_all_results_meet_threshold(self, full_export: ExportData):
        """All returned users have at least MIN_BEHAVIOR_INSTANCES pinned messages."""
        result = pinned_authors(full_export.messages)
        for item in result:
            assert item["pinned_count"] >= MIN_BEHAVIOR_INSTANCES

    def test_handles_empty_messages(self):
        result = pinned_authors([])
        assert result == []


class TestContentThresholdFiltering:
    """Tests for activity threshold filtering in content stats."""

    def test_top_attachment_posters_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in attachment poster results."""
        qualified = {"400"}  # diana only
        result = top_attachment_posters(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "400"

    def test_top_attachment_posters_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means empty results."""
        result = top_attachment_posters(full_export.messages, qualified_authors=set())
        assert result == []

    def test_top_attachment_posters_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = top_attachment_posters(full_export.messages, qualified_authors=None)
        assert result == []

    def test_attachment_breakdown_excludes_non_qualified(self, full_export: ExportData):
        """Only attachments from qualified authors are counted."""
        qualified = {"400"}  # diana only - has 2 attachments (video + pdf)
        result = attachment_breakdown(full_export.messages, qualified_authors=qualified)
        assert result["total"] == 2
        assert result["video"] == 1
        assert result["other"] == 1

    def test_attachment_breakdown_with_empty_qualified_returns_zeros(self, full_export: ExportData):
        """Empty qualified set means no attachments counted."""
        result = attachment_breakdown(full_export.messages, qualified_authors=set())
        assert result["total"] == 0

    def test_link_sharers_filters_by_qualified(self, full_export: ExportData):
        """Only qualified authors appear in link sharer results."""
        qualified = {"500"}  # eve only - has youtube link
        result = link_sharers(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert result[0]["author_id"] == "500"

    def test_link_sharers_with_none_returns_empty(self, full_export: ExportData):
        """None qualified_authors uses computed threshold (no fixture users qualify)."""
        result = link_sharers(full_export.messages, qualified_authors=None)
        assert result == []

    def test_link_domain_breakdown_excludes_non_qualified(self, full_export: ExportData):
        """Only links from qualified authors are counted."""
        qualified = {"500"}  # eve only - has youtube.com
        result = link_domain_breakdown(full_export.messages, qualified_authors=qualified)
        assert len(result) == 1
        assert "youtube" in result[0]["domain"]

    def test_link_domain_breakdown_with_empty_qualified_returns_empty(self, full_export: ExportData):
        """Empty qualified set means no links counted."""
        result = link_domain_breakdown(full_export.messages, qualified_authors=set())
        assert result == []
