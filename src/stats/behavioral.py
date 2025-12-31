"""Behavioral patterns statistics: posting behavior analysis."""
import re
from collections import Counter
from datetime import timedelta

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    MIN_BEHAVIOR_INSTANCES,
)

# Comprehensive emoji regex pattern for unicode emoji detection
# Covers most emoji ranges: emoticons, symbols, dingbats, supplemental symbols
EMOJI_PATTERN = re.compile(
    r"[\U0001F600-\U0001F64F"  # Emoticons
    r"\U0001F300-\U0001F5FF"   # Misc Symbols and Pictographs
    r"\U0001F680-\U0001F6FF"   # Transport and Map
    r"\U0001F1E0-\U0001F1FF"   # Flags
    r"\U00002702-\U000027B0"   # Dingbats
    r"\U0001F900-\U0001F9FF"   # Supplemental Symbols
    r"\U0001FA00-\U0001FA6F"   # Chess Symbols
    r"\U0001FA70-\U0001FAFF"   # Symbols Extended-A
    r"\U00002600-\U000026FF"   # Misc symbols
    r"\U00002300-\U000023FF"   # Misc Technical
    r"]+",
    re.UNICODE
)

# Threshold constants from context.md
ESSAY_WORD_THRESHOLD = 50
LATE_EDIT_THRESHOLD = timedelta(hours=1)
MIN_CAPSLOCK_LETTERS = 3
CAPSLOCK_RATIO_THRESHOLD = 0.5


def _is_emoji_only(content: str) -> bool:
    """Check if content consists only of emoji characters (and whitespace)."""
    if not content or not content.strip():
        return False
    # Remove all emoji characters, check if only whitespace remains
    stripped = EMOJI_PATTERN.sub("", content)
    return stripped.strip() == ""


def _word_count(content: str) -> int:
    """Count words in content."""
    if not content:
        return 0
    return len(content.split())


def _is_capslock_message(content: str) -> bool:
    """Check if message is CAPSLOCK (>50% uppercase, >3 letter chars)."""
    if not content:
        return False
    letters = [c for c in content if c.isalpha()]
    if len(letters) <= MIN_CAPSLOCK_LETTERS:
        return False
    uppercase_count = sum(1 for c in letters if c.isupper())
    return uppercase_count / len(letters) > CAPSLOCK_RATIO_THRESHOLD


def emoji_only_posters(messages: list[Message]) -> list[dict]:
    """Rank users by emoji-only message count.

    This is a rare behavior stat. Users must post at least MIN_BEHAVIOR_INSTANCES
    (3) emoji-only messages to appear in results, regardless of their total message count.

    Returns list of dicts with author_id, author_name, emoji_only_count,
    sorted descending by count. Only includes authors who posted at least
    MIN_BEHAVIOR_INSTANCES emoji-only messages.
    """
    if not messages:
        return []

    emoji_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if _is_emoji_only(msg.content):
            emoji_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "emoji_only_count": count,
        }
        for author_id, count in emoji_counts.most_common()
        if count >= MIN_BEHAVIOR_INSTANCES
    ]


def one_word_responders(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by one-word message count (excluding emoji-only).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns list of dicts with author_id, author_name, one_word_count,
    sorted descending by count. Only includes qualified authors who posted
    at least 1 one-word message.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    one_word_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        # Skip emoji-only messages
        if _is_emoji_only(msg.content):
            continue
        if _word_count(msg.content) == 1:
            one_word_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "one_word_count": count,
        }
        for author_id, count in one_word_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def essay_writers(messages: list[Message]) -> list[dict]:
    """Rank users by essay message count (>50 words).

    This is a rare behavior stat. Users must write at least MIN_BEHAVIOR_INSTANCES
    (3) essays to appear in results, regardless of their total message count.

    Returns list of dicts with author_id, author_name, essay_count,
    sorted descending by count. Only includes authors who posted at least
    MIN_BEHAVIOR_INSTANCES essay-length messages.
    """
    if not messages:
        return []

    essay_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if _word_count(msg.content) > ESSAY_WORD_THRESHOLD:
            essay_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "essay_count": count,
        }
        for author_id, count in essay_counts.most_common()
        if count >= MIN_BEHAVIOR_INSTANCES
    ]


def question_askers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by question count (messages ending with ?).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns list of dicts with author_id, author_name, question_count,
    sorted descending by count. Only includes qualified authors who asked
    at least 1 question.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    question_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.content and msg.content.strip().endswith("?"):
            question_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "question_count": count,
        }
        for author_id, count in question_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def capslock_enthusiasts(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by CAPSLOCK message count (>50% uppercase, >3 letters).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns list of dicts with author_id, author_name, capslock_count,
    sorted descending by count. Only includes qualified authors who posted
    at least 1 CAPSLOCK message.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    capslock_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if _is_capslock_message(msg.content):
            capslock_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "capslock_count": count,
        }
        for author_id, count in capslock_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def ghost_editors(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by edit ratio (edited/total messages).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns list of dicts with author_id, author_name, edited_count,
    total_messages, edit_ratio, sorted descending by edit_ratio.
    Only includes qualified authors who edited at least 1 message.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    edited_counts: Counter[str] = Counter()
    total_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        total_counts[msg.author.id] += 1
        author_names[msg.author.id] = msg.author.name
        if msg.timestamp_edited is not None:
            edited_counts[msg.author.id] += 1

    results = []
    for author_id in edited_counts:
        edited = edited_counts[author_id]
        total = total_counts[author_id]
        results.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "edited_count": edited,
            "total_messages": total,
            "edit_ratio": edited / total,
        })

    results = sorted(results, key=lambda x: x["edit_ratio"], reverse=True)
    return filter_qualified_authors(results, qualified_authors)


def late_editors(messages: list[Message]) -> list[dict]:
    """Rank users by late edit count (edits >1 hour after posting).

    This is a rare behavior stat. Users must have at least MIN_BEHAVIOR_INSTANCES
    (3) late edits to appear in results, regardless of their total message count.

    Returns list of dicts with author_id, author_name, late_edit_count,
    sorted descending by count. Only includes authors who made at least
    MIN_BEHAVIOR_INSTANCES late edits.
    """
    if not messages:
        return []

    late_edit_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.timestamp_edited is not None:
            edit_delay = msg.timestamp_edited - msg.timestamp
            if edit_delay > LATE_EDIT_THRESHOLD:
                late_edit_counts[msg.author.id] += 1
                author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "late_edit_count": count,
        }
        for author_id, count in late_edit_counts.most_common()
        if count >= MIN_BEHAVIOR_INSTANCES
    ]


def monologue_kings(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by max consecutive message streak.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns list of dicts with author_id, author_name, max_streak,
    sorted descending by max_streak. Only includes qualified authors who posted.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Sort messages by timestamp to ensure correct order
    sorted_msgs = sorted(messages, key=lambda m: m.timestamp)

    max_streaks: dict[str, int] = {}
    author_names: dict[str, str] = {}
    current_author: str | None = None
    current_streak = 0

    for msg in sorted_msgs:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name

        if author_id == current_author:
            current_streak += 1
        else:
            # Save previous streak if exists
            if current_author is not None:
                max_streaks[current_author] = max(
                    max_streaks.get(current_author, 0), current_streak
                )
            current_author = author_id
            current_streak = 1

    # Save final streak
    if current_author is not None:
        max_streaks[current_author] = max(
            max_streaks.get(current_author, 0), current_streak
        )

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "max_streak": streak,
        }
        for author_id, streak in max_streaks.items()
    ]

    results = sorted(results, key=lambda x: x["max_streak"], reverse=True)
    return filter_qualified_authors(results, qualified_authors)


def self_repliers(messages: list[Message]) -> list[dict]:
    """Rank users by self-reply count (replies to own messages).

    This is a rare behavior stat. Users must self-reply at least MIN_BEHAVIOR_INSTANCES
    (3) times to appear in results, regardless of their total message count.

    Returns list of dicts with author_id, author_name, self_reply_count,
    sorted descending by count. Only includes authors who self-replied
    at least MIN_BEHAVIOR_INSTANCES times.
    """
    if not messages:
        return []

    # Build message ID -> author ID map
    msg_authors: dict[str, str] = {}
    for msg in messages:
        msg_authors[msg.id] = msg.author.id

    self_reply_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.reference is not None:
            referenced_author = msg_authors.get(msg.reference.message_id)
            if referenced_author == msg.author.id:
                self_reply_counts[msg.author.id] += 1
                author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "self_reply_count": count,
        }
        for author_id, count in self_reply_counts.most_common()
        if count >= MIN_BEHAVIOR_INSTANCES
    ]


def attachment_only_posts(messages: list[Message]) -> list[dict]:
    """Rank users by attachment-only post count (attachments with no text).

    This is a rare behavior stat. Users must post at least MIN_BEHAVIOR_INSTANCES
    (3) attachment-only messages to appear in results, regardless of their
    total message count.

    Returns list of dicts with author_id, author_name, attachment_only_count,
    sorted descending by count. Only includes authors who posted at least
    MIN_BEHAVIOR_INSTANCES attachment-only messages.
    """
    if not messages:
        return []

    attachment_only_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        # Must have attachments and empty/whitespace-only content
        if msg.attachments and not msg.content.strip():
            attachment_only_counts[msg.author.id] += 1
            author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "attachment_only_count": count,
        }
        for author_id, count in attachment_only_counts.most_common()
        if count >= MIN_BEHAVIOR_INSTANCES
    ]
