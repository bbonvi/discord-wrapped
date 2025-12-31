"""Meta statistics: summary stats about the export."""
from collections import Counter
from datetime import datetime

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    MIN_BEHAVIOR_INSTANCES,
)


def bot_interactions(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Count messages that mention or reply to bots per user.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, interaction_count,
        sorted descending by interaction_count. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Build message ID -> author info for reply detection
    msg_authors: dict[str, tuple[str, bool]] = {}  # msg_id -> (author_id, is_bot)
    for msg in messages:
        msg_authors[msg.id] = (msg.author.id, msg.author.is_bot)

    interaction_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        # Skip bot messages
        if msg.author.is_bot:
            continue

        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        is_bot_interaction = False

        # Check if any mention is a bot
        for mention in msg.mentions:
            if mention.is_bot:
                is_bot_interaction = True
                break

        # Check if reply to a bot
        if not is_bot_interaction and msg.reference is not None:
            replied_info = msg_authors.get(msg.reference.message_id)
            if replied_info and replied_info[1]:  # is_bot
                is_bot_interaction = True

        if is_bot_interaction:
            interaction_counts[author_id] += 1

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "interaction_count": count,
        }
        for author_id, count in interaction_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def sticker_collectors(
    messages: list[Message],
) -> list[dict]:
    """Count unique stickers used per user.

    This is a rare behavior stat - requires ≥3 unique stickers.

    Args:
        messages: List of messages to analyze

    Returns:
        List of dicts with author_id, author_name, unique_sticker_count,
        sticker_names (list), sorted descending by unique_sticker_count.
        Only includes users with ≥3 unique stickers.
    """
    if not messages:
        return []

    sticker_usage: dict[str, set[str]] = {}  # author_id -> set of sticker names
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.stickers:
            author_id = msg.author.id
            author_names[author_id] = msg.author.name
            if author_id not in sticker_usage:
                sticker_usage[author_id] = set()
            for sticker in msg.stickers:
                sticker_usage[author_id].add(sticker.name)

    results = []
    for author_id, stickers in sticker_usage.items():
        if len(stickers) >= MIN_BEHAVIOR_INSTANCES:
            results.append({
                "author_id": author_id,
                "author_name": author_names[author_id],
                "unique_sticker_count": len(stickers),
                "sticker_names": sorted(stickers),
            })

    return sorted(results, key=lambda x: x["unique_sticker_count"], reverse=True)


def total_messages(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Count total messages from qualified users.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with total_count, qualified_count, unqualified_count.
    """
    if not messages:
        return {"total_count": 0, "qualified_count": 0, "unqualified_count": 0}

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    total = len(messages)
    qualified = sum(1 for msg in messages if msg.author.id in qualified_authors)

    return {
        "total_count": total,
        "qualified_count": qualified,
        "unqualified_count": total - qualified,
    }


def active_users(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Count unique users meeting activity threshold.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with total_users, qualified_users, user_list (qualified user details).
    """
    if not messages:
        return {"total_users": 0, "qualified_users": 0, "user_list": []}

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Count all unique users
    all_users: set[str] = set()
    user_names: dict[str, str] = {}
    user_message_counts: Counter[str] = Counter()

    for msg in messages:
        all_users.add(msg.author.id)
        user_names[msg.author.id] = msg.author.name
        user_message_counts[msg.author.id] += 1

    user_list = [
        {
            "author_id": uid,
            "author_name": user_names[uid],
            "message_count": user_message_counts[uid],
        }
        for uid in qualified_authors
        if uid in user_names
    ]
    user_list = sorted(user_list, key=lambda x: x["message_count"], reverse=True)

    return {
        "total_users": len(all_users),
        "qualified_users": len(qualified_authors),
        "user_list": user_list,
    }


def date_range(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Get date range of messages from qualified users.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with first_message (ISO format), last_message (ISO format),
        duration_days. Based only on qualified users' messages.
    """
    if not messages:
        return {"first_message": None, "last_message": None, "duration_days": 0}

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    qualified_msgs = [msg for msg in messages if msg.author.id in qualified_authors]

    if not qualified_msgs:
        return {"first_message": None, "last_message": None, "duration_days": 0}

    timestamps = [msg.timestamp for msg in qualified_msgs]
    first = min(timestamps)
    last = max(timestamps)
    duration = (last - first).days

    return {
        "first_message": first.isoformat(),
        "last_message": last.isoformat(),
        "duration_days": duration,
    }
