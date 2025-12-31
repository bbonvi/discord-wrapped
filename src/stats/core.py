"""Core activity statistics: message counts, temporal distribution, streaks."""
from collections import Counter, defaultdict
from datetime import date

from src.models import Message


def top_posters(messages: list[Message]) -> list[dict]:
    """Rank users by message count.

    Returns list of dicts with author_id, author_name, count, sorted descending.
    """
    if not messages:
        return []

    counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        counts[msg.author.id] += 1
        author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "count": count,
        }
        for author_id, count in counts.most_common()
    ]


def top_chatters_by_words(messages: list[Message]) -> list[dict]:
    """Rank users by total word count.

    Word count is computed by splitting content on whitespace.
    Empty content contributes 0 words.
    """
    if not messages:
        return []

    word_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        words = len(msg.content.split()) if msg.content else 0
        word_counts[msg.author.id] += words
        author_names[msg.author.id] = msg.author.name

    return [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "word_count": count,
        }
        for author_id, count in word_counts.most_common()
    ]


def active_hours(messages: list[Message]) -> dict[int, int]:
    """Hourly message distribution histogram [0-23].

    Returns dict mapping hour (0-23) to message count.
    """
    histogram = {h: 0 for h in range(24)}

    for msg in messages:
        hour = msg.timestamp.hour
        histogram[hour] += 1

    return histogram


def active_days(messages: list[Message]) -> dict[str, int]:
    """Weekday message distribution histogram.

    Returns dict mapping weekday name to message count.
    """
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
    histogram = {d: 0 for d in day_names}

    for msg in messages:
        weekday = msg.timestamp.weekday()
        histogram[day_names[weekday]] += 1

    return histogram


def peak_day(messages: list[Message]) -> dict | None:
    """Find calendar date with most messages.

    Returns dict with date (ISO format string) and count, or None if empty.
    """
    if not messages:
        return None

    date_counts: Counter[date] = Counter()
    for msg in messages:
        msg_date = msg.timestamp.date()
        date_counts[msg_date] += 1

    peak_date, peak_count = date_counts.most_common(1)[0]
    return {
        "date": peak_date.isoformat(),
        "count": peak_count,
    }


def message_streaks(messages: list[Message]) -> list[dict]:
    """Compute longest consecutive active days per user.

    Returns list of dicts with author_id, author_name, streak_days,
    sorted descending by streak length.
    """
    if not messages:
        return []

    author_names: dict[str, str] = {}
    author_dates: dict[str, set[date]] = defaultdict(set)

    for msg in messages:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        author_dates[author_id].add(msg.timestamp.date())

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

    return sorted(results, key=lambda x: x["streak_days"], reverse=True)
