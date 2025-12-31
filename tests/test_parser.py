"""Tests for Discord export parser."""
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.models import ExportData, Message, Author, Reaction, Attachment, Sticker
from src.parser import load_export, parse_datetime, parse_export


class TestParseDatetime:
    """Tests for datetime parsing."""

    def test_parse_iso_with_timezone(self):
        result = parse_datetime("2025-01-01T10:00:00+00:00")
        assert result == datetime(2025, 1, 1, 10, 0, 0, tzinfo=timezone.utc)

    def test_parse_with_milliseconds(self):
        result = parse_datetime("2025-01-01T00:08:01.912+00:00")
        assert result.year == 2025
        assert result.month == 1
        assert result.day == 1
        assert result.hour == 0
        assert result.minute == 8
        assert result.second == 1
        assert result.microsecond == 912000

    def test_parse_none(self):
        assert parse_datetime(None) is None

    def test_parse_empty_string(self):
        assert parse_datetime("") is None


class TestLoadMinimalExport:
    """Tests for loading minimal fixture."""

    def test_load_minimal_fixture(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        assert isinstance(export, ExportData)

    def test_minimal_guild(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        assert export.guild.id == "123456789"
        assert export.guild.name == "Test Server"

    def test_minimal_channel(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        assert export.channel.id == "987654321"
        assert export.channel.name == "chat"

    def test_minimal_message_count(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        assert len(export.messages) == 5

    def test_minimal_unique_authors(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        author_ids = {m.author.id for m in export.messages}
        assert author_ids == {"100", "200"}

    def test_minimal_message_content(self, minimal_export_path: Path):
        export = load_export(minimal_export_path)
        first_msg = export.messages[0]
        assert first_msg.content == "Hello everyone!"
        assert first_msg.author.name == "alice"


class TestLoadFullExport:
    """Tests for loading comprehensive fixture."""

    def test_load_full_fixture(self, full_export_path: Path):
        export = load_export(full_export_path)
        assert isinstance(export, ExportData)

    def test_full_message_count(self, full_export_path: Path):
        export = load_export(full_export_path)
        assert len(export.messages) >= 50

    def test_full_unique_authors(self, full_export_path: Path):
        export = load_export(full_export_path)
        author_ids = {m.author.id for m in export.messages}
        # 5 regular users + 1 bot
        assert len(author_ids) == 6

    def test_full_date_range(self, full_export_path: Path):
        export = load_export(full_export_path)
        assert export.date_range.after.year == 2025
        assert export.date_range.before.year == 2025


class TestParseReactions:
    """Tests for reaction parsing."""

    def test_reaction_with_users(self, full_export_path: Path):
        export = load_export(full_export_path)
        # First message (pinned welcome) has reactions
        msg = export.messages[0]
        assert len(msg.reactions) == 1
        reaction = msg.reactions[0]
        assert reaction.emoji.name == "👍"
        assert reaction.count == 5
        assert len(reaction.users) == 5

    def test_custom_emoji_reaction(self, full_export_path: Path):
        export = load_export(full_export_path)
        # Message 4 has custom emoji reaction
        msg = next(m for m in export.messages if m.id == "4")
        reaction = msg.reactions[0]
        assert reaction.emoji.id == "emoji1"
        assert reaction.emoji.name == "custom_emoji"


class TestParseAttachments:
    """Tests for attachment parsing."""

    def test_image_attachment(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "4")
        assert len(msg.attachments) == 1
        att = msg.attachments[0]
        assert att.file_name == "cool_image.png"
        assert att.content_type == "image/png"
        assert att.file_size_bytes == 102400

    def test_video_attachment(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "5")
        att = msg.attachments[0]
        assert att.content_type == "video/mp4"

    def test_gif_attachment(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "12")
        att = msg.attachments[0]
        assert att.content_type == "image/gif"


class TestParseReplies:
    """Tests for reply message parsing."""

    def test_reply_has_reference(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "3")
        assert msg.type == "Reply"
        assert msg.reference is not None
        assert msg.reference.message_id == "2"

    def test_self_reply(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "25")
        assert msg.type == "Reply"
        assert msg.reference.message_id == "24"
        # Author of both messages is diana (id=400)
        parent = next(m for m in export.messages if m.id == "24")
        assert msg.author.id == parent.author.id


class TestParseStickers:
    """Tests for sticker parsing."""

    def test_sticker_present(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "18")
        assert len(msg.stickers) == 1
        sticker = msg.stickers[0]
        assert sticker.name == "PartyBlob"
        assert sticker.format == "Png"


class TestParseInlineEmojis:
    """Tests for inline emoji parsing."""

    def test_unicode_emoji(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "2")
        assert len(msg.inline_emojis) == 2
        emoji_names = {e.name for e in msg.inline_emojis}
        assert "wave" in emoji_names
        assert "smile" in emoji_names

    def test_custom_emoji(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "24")
        assert len(msg.inline_emojis) == 2
        custom = next(e for e in msg.inline_emojis if e.id == "emoji2")
        assert custom.name == "custom_emoji"
        assert custom.image_url == "https://example.com/emoji2.png"

    def test_animated_emoji(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "24")
        animated = next(e for e in msg.inline_emojis if e.id == "emoji3")
        assert animated.is_animated is True


class TestParseMentions:
    """Tests for mention parsing."""

    def test_user_mention(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "31")
        assert len(msg.mentions) == 1
        mention = msg.mentions[0]
        assert mention.id == "100"
        assert mention.name == "alice"

    def test_bot_mention(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "13")
        mention = msg.mentions[0]
        assert mention.is_bot is True
        assert mention.id == "600"


class TestParseEmbeds:
    """Tests for embed parsing."""

    def test_youtube_embed(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "7")
        assert len(msg.embeds) == 1
        embed = msg.embeds[0]
        assert "youtube.com" in embed.url
        assert embed.title is not None


class TestParseEditedMessages:
    """Tests for edited message parsing."""

    def test_edited_timestamp(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "4")
        assert msg.timestamp_edited is not None
        assert msg.timestamp_edited > msg.timestamp

    def test_late_edit(self, full_export_path: Path):
        export = load_export(full_export_path)
        # Message 11 was edited 2.5 hours later
        msg = next(m for m in export.messages if m.id == "11")
        assert msg.timestamp_edited is not None
        diff = msg.timestamp_edited - msg.timestamp
        assert diff.total_seconds() > 3600  # More than 1 hour


class TestParsePinnedMessages:
    """Tests for pinned message parsing."""

    def test_pinned_message(self, full_export_path: Path):
        export = load_export(full_export_path)
        pinned = [m for m in export.messages if m.is_pinned]
        assert len(pinned) >= 1
        # First message is pinned welcome
        assert any(m.id == "1" for m in pinned)


class TestParseBotMessages:
    """Tests for bot message parsing."""

    def test_bot_author(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "14")
        assert msg.author.is_bot is True
        assert msg.author.name == "testbot"


class TestParseAuthorRoles:
    """Tests for author role parsing."""

    def test_author_with_roles(self, full_export_path: Path):
        export = load_export(full_export_path)
        msg = next(m for m in export.messages if m.id == "1")
        assert len(msg.author.roles) >= 1
        admin_role = msg.author.roles[0]
        assert admin_role.name == "Admin"
        assert admin_role.color == "#FF0000"
