"""Activity thresholds and timezone helpers for statistical fairness.

Thresholds ensure users with minimal activity don't appear in rankings,
preventing statistical noise from casual participants.
"""
import os
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

from src.models import Message

# Base participation threshold: users must have this many messages to appear in rankings
MIN_MESSAGES = 200

# Rare behavior threshold: for stats like essay_writers, pinned_authors
MIN_BEHAVIOR_INSTANCES = 3

# Minimum replies for meaningful response time average
MIN_REPLIES = 5

# Default timezone for time-based stats
DEFAULT_TIMEZONE = "Europe/Moscow"

# Author IDs to exclude from all rankings (comma-separated in env var)
_excluded_ids_raw = os.environ.get("EXCLUDED_AUTHOR_IDS", "")
EXCLUDED_AUTHOR_IDS: set[str] = {
    id_.strip() for id_ in _excluded_ids_raw.split(",") if id_.strip()
}


def get_qualified_authors(
    messages: list[Message],
    min_messages: int = MIN_MESSAGES,
    exclude_bots: bool = True,
    exclude_deleted: bool = True,
) -> set[str]:
    """Return author IDs with at least min_messages.

    Args:
        messages: List of messages to analyze
        min_messages: Minimum message count to qualify (default: MIN_MESSAGES)
        exclude_bots: If True, exclude bot accounts from qualified authors
        exclude_deleted: If True, exclude "Deleted User" accounts

    Returns:
        Set of author IDs meeting the threshold
    """
    if not messages:
        return set()

    counts: Counter[str] = Counter()
    bot_ids: set[str] = set()
    deleted_ids: set[str] = set()

    for msg in messages:
        counts[msg.author.id] += 1
        if msg.author.is_bot:
            bot_ids.add(msg.author.id)
        if msg.author.name == "Deleted User":
            deleted_ids.add(msg.author.id)

    qualified = {author_id for author_id, count in counts.items() if count >= min_messages}

    if exclude_bots:
        qualified -= bot_ids
    if exclude_deleted:
        qualified -= deleted_ids

    # Always exclude manually specified IDs
    qualified -= EXCLUDED_AUTHOR_IDS

    return qualified


def filter_qualified_authors(results: list[dict], qualified: set[str]) -> list[dict]:
    """Filter results to only include qualified authors.

    Args:
        results: List of result dicts with 'author_id' key
        qualified: Set of qualified author IDs

    Returns:
        Filtered list preserving original order
    """
    return [r for r in results if r["author_id"] in qualified]


def convert_to_timezone(dt: datetime, tz_name: str = DEFAULT_TIMEZONE) -> datetime:
    """Convert datetime to specified timezone.

    Args:
        dt: Datetime object (should be timezone-aware, typically UTC)
        tz_name: IANA timezone name (default: Europe/Moscow)

    Returns:
        Datetime converted to target timezone
    """
    target_tz = ZoneInfo(tz_name)
    return dt.astimezone(target_tz)
