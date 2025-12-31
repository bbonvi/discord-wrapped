"""Core activity statistics: message counts, temporal distribution, streaks."""
from collections import Counter, defaultdict
from datetime import date

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    convert_to_timezone,
    DEFAULT_TIMEZONE,
)


def top_posters(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by message count.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, count, sorted descending.
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        counts[msg.author.id] += 1
        author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "count": count,
        }
        for author_id, count in counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def top_chatters_by_words(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by total word count.

    Word count is computed by splitting content on whitespace.
    Empty content contributes 0 words.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, word_count, sorted descending.
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    word_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        words = len(msg.content.split()) if msg.content else 0
        word_counts[msg.author.id] += words
        author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "word_count": count,
        }
        for author_id, count in word_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def active_hours(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> dict[int, int]:
    """Hourly message distribution histogram [0-23].

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for hour extraction (default: Europe/Moscow)

    Returns:
        Dict mapping hour (0-23) to message count.
        Only counts messages from qualified authors.
    """
    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    histogram = {h: 0 for h in range(24)}

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        hour = local_time.hour
        histogram[hour] += 1

    return histogram


def active_days(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> dict[str, int]:
    """Weekday message distribution histogram.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for weekday extraction (default: Europe/Moscow)

    Returns:
        Dict mapping weekday name to message count.
        Only counts messages from qualified authors.
    """
    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
    histogram = {d: 0 for d in day_names}

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        weekday = local_time.weekday()
        histogram[day_names[weekday]] += 1

    return histogram


def peak_day(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> dict | None:
    """Find calendar date with most messages.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for date extraction (default: Europe/Moscow)

    Returns:
        Dict with date (ISO format string) and count, or None if no qualified messages.
    """
    if not messages:
        return None

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    date_counts: Counter[date] = Counter()
    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        msg_date = local_time.date()
        date_counts[msg_date] += 1

    if not date_counts:
        return None

    peak_date, peak_count = date_counts.most_common(1)[0]
    return {
        "date": peak_date.isoformat(),
        "count": peak_count,
    }


def message_streaks(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> list[dict]:
    """Compute longest consecutive active days per user.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for date extraction (default: Europe/Moscow)

    Returns:
        List of dicts with author_id, author_name, streak_days,
        sorted descending by streak length. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    author_names: dict[str, str] = {}
    author_dates: dict[str, set[date]] = defaultdict(set)

    for msg in messages:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        author_dates[author_id].add(local_time.date())

    def longest_streak(dates: set[date]) -> int:
        if not dates:
            return 0
        sorted_dates = sorted(dates)
        max_streak = current_streak = 1

        for i in range(1, len(sorted_dates)):
            diff = (sorted_dates[i] - sorted_dates[i - 1]).days
            if diff == 1:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            elif diff > 1:
                current_streak = 1

        return max_streak

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "streak_days": longest_streak(dates),
        }
        for author_id, dates in author_dates.items()
    ]

    results = sorted(results, key=lambda x: x["streak_days"], reverse=True)
    return filter_qualified_authors(results, qualified_authors)
