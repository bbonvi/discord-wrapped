"""JSON parser for Discord chat exports."""
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import (
    Attachment,
    Author,
    Channel,
    DateRange,
    Embed,
    Emoji,
    ExportData,
    Guild,
    Mention,
    Message,
    Reaction,
    Reference,
    Role,
    Sticker,
)


def parse_datetime(value: str | None) -> datetime | None:
    """Parse ISO8601 datetime string to datetime object."""
    if not value:
        return None
    # Handle timezone offset format (+00:00)
    # Python's fromisoformat handles this in 3.11+
    return datetime.fromisoformat(value)


def parse_role(data: dict[str, Any]) -> Role:
    """Parse role from JSON dict."""
    return Role(
        id=data["id"],
        name=data["name"],
        color=data.get("color"),
        position=data.get("position", 0),
    )


def parse_emoji(data: dict[str, Any]) -> Emoji:
    """Parse emoji from JSON dict."""
    return Emoji(
        id=data.get("id"),
        name=data["name"],
        code=data.get("code", data["name"]),
        is_animated=data.get("isAnimated", False),
        image_url=data.get("imageUrl"),
    )


def parse_author(data: dict[str, Any]) -> Author:
    """Parse author from JSON dict."""
    roles = [parse_role(r) for r in data.get("roles", [])]
    return Author(
        id=data["id"],
        name=data["name"],
        discriminator=data.get("discriminator", "0000"),
        nickname=data.get("nickname"),
        color=data.get("color"),
        is_bot=data.get("isBot", False),
        roles=roles,
        avatar_url=data.get("avatarUrl"),
    )


def parse_mention(data: dict[str, Any]) -> Mention:
    """Parse mention from JSON dict."""
    return Mention(
        id=data["id"],
        name=data["name"],
        discriminator=data.get("discriminator", "0000"),
        nickname=data.get("nickname"),
        is_bot=data.get("isBot", False),
    )


def parse_reaction(data: dict[str, Any]) -> Reaction:
    """Parse reaction from JSON dict."""
    emoji = parse_emoji(data["emoji"])
    users = [parse_author(u) for u in data.get("users", [])]
    return Reaction(
        emoji=emoji,
        count=data.get("count", 0),
        users=users,
    )


def parse_attachment(data: dict[str, Any]) -> Attachment:
    """Parse attachment from JSON dict."""
    return Attachment(
        id=data["id"],
        url=data["url"],
        file_name=data["fileName"],
        file_size_bytes=data.get("fileSizeBytes", 0),
        content_type=data.get("contentType"),
    )


def parse_embed(data: dict[str, Any]) -> Embed:
    """Parse embed from JSON dict."""
    return Embed(
        url=data.get("url"),
        title=data.get("title"),
        description=data.get("description"),
    )


def parse_sticker(data: dict[str, Any]) -> Sticker:
    """Parse sticker from JSON dict."""
    return Sticker(
        id=data["id"],
        name=data["name"],
        format=data.get("format", "Png"),
    )


def parse_reference(data: dict[str, Any] | None) -> Reference | None:
    """Parse message reference from JSON dict."""
    if not data:
        return None
    return Reference(
        message_id=data["messageId"],
        channel_id=data["channelId"],
        guild_id=data.get("guildId"),
    )


def parse_message(data: dict[str, Any]) -> Message:
    """Parse message from JSON dict."""
    return Message(
        id=data["id"],
        type=data["type"],
        timestamp=parse_datetime(data["timestamp"]),
        timestamp_edited=parse_datetime(data.get("timestampEdited")),
        call_ended_timestamp=parse_datetime(data.get("callEndedTimestamp")),
        is_pinned=data.get("isPinned", False),
        content=data.get("content") or "",
        author=parse_author(data["author"]),
        attachments=[parse_attachment(a) for a in data.get("attachments", [])],
        embeds=[parse_embed(e) for e in data.get("embeds", [])],
        stickers=[parse_sticker(s) for s in data.get("stickers", [])],
        reactions=[parse_reaction(r) for r in data.get("reactions", [])],
        mentions=[parse_mention(m) for m in data.get("mentions", [])],
        inline_emojis=[parse_emoji(e) for e in data.get("inlineEmojis", [])],
        reference=parse_reference(data.get("reference")),
    )


def parse_guild(data: dict[str, Any]) -> Guild:
    """Parse guild from JSON dict."""
    return Guild(
        id=data["id"],
        name=data["name"],
        icon_url=data.get("iconUrl"),
    )


def parse_channel(data: dict[str, Any]) -> Channel:
    """Parse channel from JSON dict."""
    return Channel(
        id=data["id"],
        name=data["name"],
        type=data.get("type", "GuildTextChat"),
        category_id=data.get("categoryId"),
        category=data.get("category"),
        topic=data.get("topic"),
    )


def parse_date_range(data: dict[str, Any]) -> DateRange:
    """Parse date range from JSON dict."""
    return DateRange(
        after=parse_datetime(data["after"]),
        before=parse_datetime(data["before"]),
    )


def parse_export(data: dict[str, Any]) -> ExportData:
    """Parse complete export from JSON dict."""
    return ExportData(
        guild=parse_guild(data["guild"]),
        channel=parse_channel(data["channel"]),
        date_range=parse_date_range(data["dateRange"]),
        messages=[parse_message(m) for m in data.get("messages", [])],
        exported_at=parse_datetime(data.get("exportedAt")),
    )


def load_export(path: str | Path) -> ExportData:
    """Load and parse Discord export from JSON file."""
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return parse_export(data)
