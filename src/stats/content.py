"""Content types statistics: attachments, links, stickers, pins."""
from src.models import Message


def top_attachment_posters(messages: list[Message]) -> list[dict]:
    """Rank users by total attachment count."""
    raise NotImplementedError()


def attachment_breakdown(messages: list[Message]) -> dict:
    """Categorize attachments by type (image, video, gif, other)."""
    raise NotImplementedError()


def gif_posters(messages: list[Message]) -> list[dict]:
    """Rank users by gif attachment count."""
    raise NotImplementedError()


def sticker_enthusiasts(messages: list[Message]) -> list[dict]:
    """Rank users by sticker usage count."""
    raise NotImplementedError()


def link_sharers(messages: list[Message]) -> list[dict]:
    """Rank users by link count (from embeds or URLs in content)."""
    raise NotImplementedError()


def link_domain_breakdown(messages: list[Message]) -> list[dict]:
    """Count links per domain."""
    raise NotImplementedError()


def pinned_authors(messages: list[Message]) -> list[dict]:
    """Rank users by pinned message count."""
    raise NotImplementedError()
