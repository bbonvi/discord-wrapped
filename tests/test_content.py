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


class TestTopAttachmentPosters:
    """Tests for top_attachment_posters stat - users ranked by attachment count."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = top_attachment_posters(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("attachment_count" in item for item in result)

    def test_sorted_descending_by_attachment_count(self, full_export: ExportData):
        result = top_attachment_posters(full_export.messages)
        counts = [item["attachment_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_diana_is_top_attachment_poster(self, full_export: ExportData):
        """Diana has 2 attachments (video in msg 5, pdf in msg 34)."""
        result = top_attachment_posters(full_export.messages)
        assert result[0]["author_id"] == "400"
        assert result[0]["author_name"] == "diana"
        assert result[0]["attachment_count"] == 2

    def test_total_attachments_correct(self, full_export: ExportData):
        """4 total attachments in full.json."""
        result = top_attachment_posters(full_export.messages)
        total = sum(item["attachment_count"] for item in result)
        assert total == 4

    def test_only_includes_users_with_attachments(self, full_export: ExportData):
        """Only diana, charlie, eve have attachments."""
        result = top_attachment_posters(full_export.messages)
        assert len(result) == 3
        author_ids = {item["author_id"] for item in result}
        assert author_ids == {"300", "400", "500"}

    def test_handles_empty_messages(self):
        result = top_attachment_posters([])
        assert result == []


class TestAttachmentBreakdown:
    """Tests for attachment_breakdown stat - attachment categorization."""

    def test_returns_dict_with_categories(self, full_export: ExportData):
        result = attachment_breakdown(full_export.messages)
        assert isinstance(result, dict)
        assert "image" in result
        assert "video" in result
        assert "gif" in result
        assert "other" in result
        assert "total" in result

    def test_image_count_correct(self, full_export: ExportData):
        """1 image (charlie's png in msg 4)."""
        result = attachment_breakdown(full_export.messages)
        assert result["image"] == 1

    def test_video_count_correct(self, full_export: ExportData):
        """1 video (diana's mp4 in msg 5)."""
        result = attachment_breakdown(full_export.messages)
        assert result["video"] == 1

    def test_gif_count_correct(self, full_export: ExportData):
        """1 gif (eve's gif in msg 12)."""
        result = attachment_breakdown(full_export.messages)
        assert result["gif"] == 1

    def test_other_count_correct(self, full_export: ExportData):
        """1 other (diana's pdf in msg 34)."""
        result = attachment_breakdown(full_export.messages)
        assert result["other"] == 1

    def test_total_matches_sum(self, full_export: ExportData):
        result = attachment_breakdown(full_export.messages)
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
    """Tests for gif_posters stat - users ranked by gif attachments."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = gif_posters(full_export.messages)
        assert isinstance(result, list)
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("gif_count" in item for item in result)

    def test_sorted_descending_by_gif_count(self, full_export: ExportData):
        result = gif_posters(full_export.messages)
        if len(result) > 1:
            counts = [item["gif_count"] for item in result]
            assert counts == sorted(counts, reverse=True)

    def test_eve_is_top_gif_poster(self, full_export: ExportData):
        """Eve has 1 gif (msg 12 - reaction.gif)."""
        result = gif_posters(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "500"
        assert result[0]["author_name"] == "eve"
        assert result[0]["gif_count"] == 1

    def test_only_includes_users_with_gifs(self, full_export: ExportData):
        """Only eve has gif attachments."""
        result = gif_posters(full_export.messages)
        assert len(result) == 1

    def test_handles_empty_messages(self):
        result = gif_posters([])
        assert result == []


class TestStickerEnthusiasts:
    """Tests for sticker_enthusiasts stat - users ranked by sticker usage."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = sticker_enthusiasts(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("sticker_count" in item for item in result)

    def test_sorted_descending_by_sticker_count(self, full_export: ExportData):
        result = sticker_enthusiasts(full_export.messages)
        counts = [item["sticker_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_eve_is_top_sticker_user(self, full_export: ExportData):
        """Eve used 2 stickers (PartyBlob in msg 18 and 46)."""
        result = sticker_enthusiasts(full_export.messages)
        assert result[0]["author_id"] == "500"
        assert result[0]["author_name"] == "eve"
        assert result[0]["sticker_count"] == 2

    def test_charlie_has_one_sticker(self, full_export: ExportData):
        """Charlie used 1 sticker (WaveBlob in msg 35)."""
        result = sticker_enthusiasts(full_export.messages)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["sticker_count"] == 1

    def test_total_sticker_uses_correct(self, full_export: ExportData):
        """3 total sticker uses in full.json."""
        result = sticker_enthusiasts(full_export.messages)
        total = sum(item["sticker_count"] for item in result)
        assert total == 3

    def test_only_includes_users_with_stickers(self, full_export: ExportData):
        """Only eve and charlie used stickers."""
        result = sticker_enthusiasts(full_export.messages)
        assert len(result) == 2

    def test_handles_empty_messages(self):
        result = sticker_enthusiasts([])
        assert result == []


class TestLinkSharers:
    """Tests for link_sharers stat - users ranked by link count."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = link_sharers(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("link_count" in item for item in result)

    def test_sorted_descending_by_link_count(self, full_export: ExportData):
        result = link_sharers(full_export.messages)
        counts = [item["link_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_three_link_sharers(self, full_export: ExportData):
        """Eve (youtube), bob (twitter), charlie (github) each shared 1 link."""
        result = link_sharers(full_export.messages)
        assert len(result) == 3
        # All have 1 link each
        assert all(item["link_count"] == 1 for item in result)

    def test_detects_url_in_content(self, full_export: ExportData):
        """Charlie's github link (msg 33) has URL in content, no embed."""
        result = link_sharers(full_export.messages)
        charlie = next(item for item in result if item["author_id"] == "300")
        assert charlie["link_count"] == 1

    def test_detects_embeds(self, full_export: ExportData):
        """Eve's youtube link (msg 7) has embed."""
        result = link_sharers(full_export.messages)
        eve = next(item for item in result if item["author_id"] == "500")
        assert eve["link_count"] == 1

    def test_handles_empty_messages(self):
        result = link_sharers([])
        assert result == []


class TestLinkDomainBreakdown:
    """Tests for link_domain_breakdown stat - domain frequency."""

    def test_returns_list_with_domain_counts(self, full_export: ExportData):
        result = link_domain_breakdown(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("domain" in item for item in result)
        assert all("count" in item for item in result)

    def test_sorted_descending_by_count(self, full_export: ExportData):
        result = link_domain_breakdown(full_export.messages)
        counts = [item["count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_youtube_domain_present(self, full_export: ExportData):
        """youtube.com from msg 7."""
        result = link_domain_breakdown(full_export.messages)
        domains = [item["domain"] for item in result]
        assert any("youtube" in d for d in domains)

    def test_twitter_domain_present(self, full_export: ExportData):
        """twitter.com from msg 17."""
        result = link_domain_breakdown(full_export.messages)
        domains = [item["domain"] for item in result]
        assert any("twitter" in d for d in domains)

    def test_github_domain_present(self, full_export: ExportData):
        """github.com from msg 33."""
        result = link_domain_breakdown(full_export.messages)
        domains = [item["domain"] for item in result]
        assert any("github" in d for d in domains)

    def test_three_unique_domains(self, full_export: ExportData):
        """3 unique domains in full.json."""
        result = link_domain_breakdown(full_export.messages)
        assert len(result) == 3

    def test_handles_empty_messages(self):
        result = link_domain_breakdown([])
        assert result == []


class TestPinnedAuthors:
    """Tests for pinned_authors stat - users ranked by pinned message count."""

    def test_returns_list_with_author_counts(self, full_export: ExportData):
        result = pinned_authors(full_export.messages)
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("author_id" in item for item in result)
        assert all("author_name" in item for item in result)
        assert all("pinned_count" in item for item in result)

    def test_sorted_descending_by_pinned_count(self, full_export: ExportData):
        result = pinned_authors(full_export.messages)
        counts = [item["pinned_count"] for item in result]
        assert counts == sorted(counts, reverse=True)

    def test_alice_has_two_pinned(self, full_export: ExportData):
        """Alice has 2 pinned messages (msg 1 and 43)."""
        result = pinned_authors(full_export.messages)
        assert len(result) == 1
        assert result[0]["author_id"] == "100"
        assert result[0]["author_name"] == "alice"
        assert result[0]["pinned_count"] == 2

    def test_only_includes_authors_with_pinned_messages(self, full_export: ExportData):
        """Only alice has pinned messages."""
        result = pinned_authors(full_export.messages)
        assert len(result) == 1

    def test_handles_empty_messages(self):
        result = pinned_authors([])
        assert result == []
