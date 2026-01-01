"""Emoji and reaction statistics: usage patterns, reaction leaders."""
from collections import Counter

from src.models import Message
from src.thresholds import get_qualified_authors, filter_qualified_authors


def top_emojis_used(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
) -> list[dict]:
    """Rank emojis by inline usage count.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with emoji_code, emoji_name, emoji_id, count, is_custom, is_animated,
        sorted descending by count. Only counts emojis from qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Count by (id, code, name, is_custom, is_animated) tuple to preserve uniqueness
    emoji_counts: Counter[tuple[str | None, str, str, bool, bool]] = Counter()

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        for emoji in msg.inline_emojis:
            is_custom = emoji.id is not None
            key = (emoji.id, emoji.code, emoji.name, is_custom, emoji.is_animated)
            emoji_counts[key] += 1

    results = [
        {
            "emoji_id": emoji_id,
            "emoji_code": code,
            "emoji_name": name,
            "count": count,
            "is_custom": is_custom,
            "is_animated": is_animated,
        }
        for (emoji_id, code, name, is_custom, is_animated), count in emoji_counts.most_common()
    ]
    return results[:top_n]


def top_reaction_emojis(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
) -> list[dict]:
    """Rank emojis by reaction usage count.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with emoji_code, emoji_name, emoji_id, count, is_custom, is_animated,
        sorted descending by count. Count is sum of reaction.count across messages.
        Only counts reactions on messages from qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    emoji_counts: Counter[tuple[str | None, str, str, bool, bool]] = Counter()

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        for reaction in msg.reactions:
            is_custom = reaction.emoji.id is not None
            key = (reaction.emoji.id, reaction.emoji.code, reaction.emoji.name, is_custom, reaction.emoji.is_animated)
            emoji_counts[key] += reaction.count

    results = [
        {
            "emoji_id": emoji_id,
            "emoji_code": code,
            "emoji_name": name,
            "count": count,
            "is_custom": is_custom,
            "is_animated": is_animated,
        }
        for (emoji_id, code, name, is_custom, is_animated), count in emoji_counts.most_common()
    ]
    return results[:top_n]


def most_reacted_messages(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 20,
) -> list[dict]:
    """Rank messages by total reaction count received.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with message_id, author_id, author_name,
        reaction_count, content_preview (truncated to 50 chars).
        Only includes messages with at least 1 reaction from qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    reacted_messages = []
    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        total_reactions = sum(r.count for r in msg.reactions)
        if total_reactions > 0:
            content_preview = msg.content[:50] if msg.content else ""
            reacted_messages.append({
                "message_id": msg.id,
                "author_id": msg.author.id,
                "author_name": msg.author.name,
                "reaction_count": total_reactions,
                "content_preview": content_preview,
            })

    results = sorted(reacted_messages, key=lambda x: x["reaction_count"], reverse=True)
    return results[:top_n]


def reaction_kings(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by total reactions received on their messages.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, reaction_count,
        sorted descending by reaction_count. Only includes qualified authors
        who received at least 1 reaction.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    reaction_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        total_reactions = sum(r.count for r in msg.reactions)
        if total_reactions > 0:
            reaction_counts[msg.author.id] += total_reactions
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "reaction_count": count,
        }
        for author_id, count in reaction_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def reaction_givers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by total reactions given.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, reactions_given,
        sorted descending by reactions_given. Counts each message a user
        appears in as a reactor (not duplicated per reaction type).
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Count how many messages each user reacted to
    giver_counts: Counter[str] = Counter()
    giver_names: dict[str, str] = {}

    for msg in messages:
        # Track unique givers per message to avoid double-counting
        # if same user reacted with multiple emojis
        seen_givers: set[str] = set()
        for reaction in msg.reactions:
            for user in reaction.users:
                if user.id not in seen_givers:
                    seen_givers.add(user.id)
                    giver_counts[user.id] += 1
                    giver_names[user.id] = user.name

    results = [
        {
            "author_id": author_id,
            "author_name": giver_names[author_id],
            "reactions_given": count,
        }
        for author_id, count in giver_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def custom_vs_unicode_ratio(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Calculate ratio of custom to unicode inline emojis.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with custom_count, unicode_count, total, and custom_ratio.
        Custom emojis have an id; unicode emojis have id=None.
        Only counts emojis from qualified authors.
    """
    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    custom_count = 0
    unicode_count = 0

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        for emoji in msg.inline_emojis:
            if emoji.id is not None:
                custom_count += 1
            else:
                unicode_count += 1

    total = custom_count + unicode_count
    custom_ratio = custom_count / total if total > 0 else 0.0

    return {
        "custom_count": custom_count,
        "unicode_count": unicode_count,
        "total": total,
        "custom_ratio": custom_ratio,
    }
