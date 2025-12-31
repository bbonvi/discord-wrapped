"""Content types statistics: attachments, links, stickers, pins."""
import re
from collections import Counter
from urllib.parse import urlparse

from src.models import Message

# URL pattern for detecting links in message content
URL_PATTERN = re.compile(r'https?://[^\s<>"]+')


def top_attachment_posters(messages: list[Message]) -> list[dict]:
    """Rank users by total attachment count.

    Returns list of dicts with author_id, author_name, attachment_count,
    sorted descending by attachment_count. Only includes authors who
    posted at least 1 attachment.
    """
    if not messages:
        return []

    attachment_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.attachments:
            attachment_counts[msg.author.id] += len(msg.attachments)
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "attachment_count": count,
        }
        for author_id, count in attachment_counts.most_common()
    ]


def _categorize_attachment(content_type: str | None, file_name: str) -> str:
    """Categorize attachment into image, video, gif, or other."""
    # GIF detection: content_type or file extension
    if content_type and "gif" in content_type.lower():
        return "gif"
    if file_name.lower().endswith(".gif"):
        return "gif"

    # Image detection
    if content_type and content_type.startswith("image/"):
        return "image"

    # Video detection
    if content_type and content_type.startswith("video/"):
        return "video"

    return "other"


def attachment_breakdown(messages: list[Message]) -> dict:
    """Categorize attachments by type (image, video, gif, other).

    Returns dict with image, video, gif, other counts and total.
    """
    counts = {"image": 0, "video": 0, "gif": 0, "other": 0, "total": 0}

    for msg in messages:
        for att in msg.attachments:
            category = _categorize_attachment(att.content_type, att.file_name)
            counts[category] += 1
            counts["total"] += 1

    return counts


def gif_posters(messages: list[Message]) -> list[dict]:
    """Rank users by gif attachment count.

    Returns list of dicts with author_id, author_name, gif_count,
    sorted descending by gif_count. Only includes authors who
    posted at least 1 gif.
    """
    if not messages:
        return []

    gif_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        for att in msg.attachments:
            if _categorize_attachment(att.content_type, att.file_name) == "gif":
                gif_counts[msg.author.id] += 1
                author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "gif_count": count,
        }
        for author_id, count in gif_counts.most_common()
    ]


def sticker_enthusiasts(messages: list[Message]) -> list[dict]:
    """Rank users by sticker usage count.

    Returns list of dicts with author_id, author_name, sticker_count,
    sorted descending by sticker_count. Only includes authors who
    used at least 1 sticker.
    """
    if not messages:
        return []

    sticker_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.stickers:
            sticker_counts[msg.author.id] += len(msg.stickers)
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "sticker_count": count,
        }
        for author_id, count in sticker_counts.most_common()
    ]


def _extract_urls(message: Message) -> list[str]:
    """Extract unique URLs from a message (embeds and content).

    Deduplicates URLs that appear in both embed and content.
    """
    urls: set[str] = set()

    # URLs from embeds
    for embed in message.embeds:
        if embed.url:
            urls.add(embed.url)

    # URLs from content
    if message.content:
        for url in URL_PATTERN.findall(message.content):
            urls.add(url)

    return list(urls)


def link_sharers(messages: list[Message]) -> list[dict]:
    """Rank users by link count (from embeds or URLs in content).

    Returns list of dicts with author_id, author_name, link_count,
    sorted descending by link_count. Only includes authors who
    shared at least 1 link.
    """
    if not messages:
        return []

    link_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        urls = _extract_urls(msg)
        if urls:
            link_counts[msg.author.id] += len(urls)
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "link_count": count,
        }
        for author_id, count in link_counts.most_common()
    ]


def link_domain_breakdown(messages: list[Message]) -> list[dict]:
    """Count links per domain.

    Returns list of dicts with domain, count,
    sorted descending by count.
    """
    if not messages:
        return []

    domain_counts: Counter[str] = Counter()

    for msg in messages:
        for url in _extract_urls(msg):
            parsed = urlparse(url)
            if parsed.netloc:
                # Remove www. prefix for cleaner grouping
                domain = parsed.netloc.lower()
                if domain.startswith("www."):
                    domain = domain[4:]
                domain_counts[domain] += 1

    return [
        {"domain": domain, "count": count}
        for domain, count in domain_counts.most_common()
    ]


def pinned_authors(messages: list[Message]) -> list[dict]:
    """Rank users by pinned message count.

    Returns list of dicts with author_id, author_name, pinned_count,
    sorted descending by pinned_count. Only includes authors who
    have at least 1 pinned message.
    """
    if not messages:
        return []

    pinned_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.is_pinned:
            pinned_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "pinned_count": count,
        }
        for author_id, count in pinned_counts.most_common()
    ]
