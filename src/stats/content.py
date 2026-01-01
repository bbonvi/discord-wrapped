"""Content types statistics: attachments, links, stickers, pins."""
import re
from collections import Counter
from urllib.parse import urlparse

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    MIN_BEHAVIOR_INSTANCES,
)

# URL pattern for detecting links in message content
URL_PATTERN = re.compile(r'https?://[^\s<>"]+')


def top_attachment_posters(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by total attachment count.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, attachment_count,
        sorted descending by attachment_count. Only includes qualified authors
        who posted at least 1 attachment.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    attachment_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.attachments:
            attachment_counts[msg.author.id] += len(msg.attachments)
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "attachment_count": count,
        }
        for author_id, count in attachment_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".svg", ".ico", ".heic", ".heif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv", ".wmv", ".m4v", ".mpeg", ".mpg"}


def _categorize_attachment(content_type: str | None, file_name: str) -> str:
    """Categorize attachment into image, video, gif, or other."""
    file_lower = file_name.lower()
    ext = "." + file_lower.rsplit(".", 1)[-1] if "." in file_lower else ""

    # GIF detection: content_type or file extension
    if content_type and "gif" in content_type.lower():
        return "gif"
    if ext == ".gif":
        return "gif"

    # Image detection: content_type or file extension
    if content_type and content_type.startswith("image/"):
        return "image"
    if ext in IMAGE_EXTENSIONS:
        return "image"

    # Video detection: content_type or file extension
    if content_type and content_type.startswith("video/"):
        return "video"
    if ext in VIDEO_EXTENSIONS:
        return "video"

    return "other"


def attachment_breakdown(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Categorize attachments by type (image, video, gif, other).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with image, video, gif, other counts and total.
        Only counts attachments from qualified authors.
    """
    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    counts = {"image": 0, "video": 0, "gif": 0, "other": 0, "total": 0}

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        for att in msg.attachments:
            category = _categorize_attachment(att.content_type, att.file_name)
            counts[category] += 1
            counts["total"] += 1

    return counts


def gif_posters(messages: list[Message]) -> list[dict]:
    """Rank users by gif attachment count.

    This is a rare behavior stat. Users must post at least MIN_BEHAVIOR_INSTANCES
    (3) gifs to appear in results, regardless of their total message count.

    Returns:
        List of dicts with author_id, author_name, gif_count,
        sorted descending by gif_count. Only includes authors who
        posted at least MIN_BEHAVIOR_INSTANCES gifs.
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
        if count >= MIN_BEHAVIOR_INSTANCES
    ]


def sticker_enthusiasts(messages: list[Message]) -> list[dict]:
    """Rank users by sticker usage count.

    This is a rare behavior stat. Users must use at least MIN_BEHAVIOR_INSTANCES
    (3) stickers to appear in results, regardless of their total message count.

    Returns:
        List of dicts with author_id, author_name, sticker_count,
        sorted descending by sticker_count. Only includes authors who
        used at least MIN_BEHAVIOR_INSTANCES stickers.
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
        if count >= MIN_BEHAVIOR_INSTANCES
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


def link_sharers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by link count (from embeds or URLs in content).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, link_count,
        sorted descending by link_count. Only includes qualified authors
        who shared at least 1 link.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    link_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        urls = _extract_urls(msg)
        if urls:
            link_counts[msg.author.id] += len(urls)
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "link_count": count,
        }
        for author_id, count in link_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


# Domains to exclude from link breakdown (GIF/media hosting, CDNs)
IGNORED_DOMAINS = {
    "tenor.com", "giphy.com", "gfycat.com", "imgur.com",
    "cdn.discordapp.com", "media.discordapp.net",
}


def link_domain_breakdown(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
) -> list[dict]:
    """Count links per domain.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with domain, count, sorted descending by count.
        Only counts links from qualified authors. Excludes GIF/media hosting.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    domain_counts: Counter[str] = Counter()

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        for url in _extract_urls(msg):
            parsed = urlparse(url)
            if parsed.netloc:
                # Remove www. prefix for cleaner grouping
                domain = parsed.netloc.lower()
                if domain.startswith("www."):
                    domain = domain[4:]
                # Skip ignored domains
                if domain not in IGNORED_DOMAINS:
                    domain_counts[domain] += 1

    results = [
        {"domain": domain, "count": count}
        for domain, count in domain_counts.most_common()
    ]
    return results[:top_n]


def pinned_authors(messages: list[Message]) -> list[dict]:
    """Rank users by pinned message count.

    This is a rare behavior stat. Users must have at least MIN_BEHAVIOR_INSTANCES
    (3) pinned messages to appear in results, regardless of their total message count.

    Returns:
        List of dicts with author_id, author_name, pinned_count,
        sorted descending by pinned_count. Only includes authors who
        have at least MIN_BEHAVIOR_INSTANCES pinned messages.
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
        if count >= MIN_BEHAVIOR_INSTANCES
    ]
