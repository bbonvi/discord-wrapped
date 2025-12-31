"""Data models for Discord chat export parsing."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Role:
    """Discord role information."""
    id: str
    name: str
    color: Optional[str] = None
    position: int = 0


@dataclass
class Emoji:
    """Emoji information for inline emojis and reactions."""
    id: Optional[str]  # None for unicode emojis
    name: str
    code: str
    is_animated: bool = False
    image_url: Optional[str] = None


@dataclass
class Author:
    """Message author information."""
    id: str
    name: str
    discriminator: str = "0000"
    nickname: Optional[str] = None
    color: Optional[str] = None
    is_bot: bool = False
    roles: list[Role] = field(default_factory=list)
    avatar_url: Optional[str] = None


@dataclass
class Mention:
    """User mention in a message."""
    id: str
    name: str
    discriminator: str = "0000"
    nickname: Optional[str] = None
    is_bot: bool = False


@dataclass
class Reaction:
    """Reaction on a message."""
    emoji: Emoji
    count: int
    users: list[Author] = field(default_factory=list)


@dataclass
class Attachment:
    """File attachment on a message."""
    id: str
    url: str
    file_name: str
    file_size_bytes: int = 0
    content_type: Optional[str] = None


@dataclass
class Embed:
    """Embedded content (links, previews)."""
    url: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None


@dataclass
class Sticker:
    """Discord sticker."""
    id: str
    name: str
    format: str = "Png"


@dataclass
class Reference:
    """Reference to another message (for replies)."""
    message_id: str
    channel_id: str
    guild_id: Optional[str] = None


@dataclass
class Message:
    """A single Discord message."""
    id: str
    type: str  # "Default", "Reply", etc.
    timestamp: datetime
    author: Author
    content: str = ""
    timestamp_edited: Optional[datetime] = None
    call_ended_timestamp: Optional[datetime] = None
    is_pinned: bool = False
    attachments: list[Attachment] = field(default_factory=list)
    embeds: list[Embed] = field(default_factory=list)
    stickers: list[Sticker] = field(default_factory=list)
    reactions: list[Reaction] = field(default_factory=list)
    mentions: list[Mention] = field(default_factory=list)
    inline_emojis: list[Emoji] = field(default_factory=list)
    reference: Optional[Reference] = None


@dataclass
class Guild:
    """Discord server (guild) information."""
    id: str
    name: str
    icon_url: Optional[str] = None


@dataclass
class Channel:
    """Discord channel information."""
    id: str
    name: str
    type: str = "GuildTextChat"
    category_id: Optional[str] = None
    category: Optional[str] = None
    topic: Optional[str] = None


@dataclass
class DateRange:
    """Export date range."""
    after: datetime
    before: datetime


@dataclass
class ExportData:
    """Root container for Discord chat export."""
    guild: Guild
    channel: Channel
    date_range: DateRange
    messages: list[Message]
    exported_at: Optional[datetime] = None
