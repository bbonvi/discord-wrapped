"""Temporal patterns statistics: time-based behavior analysis."""
from collections import Counter
from datetime import timedelta

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    convert_to_timezone,
    DEFAULT_TIMEZONE,
    MIN_REPLIES,
)

# 4 hour gap threshold for conversation kill/revival detection
SILENCE_GAP_THRESHOLD = timedelta(hours=4)

# Hour ranges for categorization
NIGHT_OWL_HOURS = range(0, 5)      # 00:00 - 04:59
EARLY_BIRD_HOURS = range(5, 8)    # 05:00 - 07:59
# Regular: 08:00 - 23:59


def fastest_responders(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    min_replies: int = MIN_REPLIES,
) -> list[dict]:
    """Rank users by average reply latency (fastest first).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        min_replies: Minimum reply count for meaningful average (default: MIN_REPLIES)

    Returns:
        List of dicts with author_id, author_name, avg_response_seconds,
        reply_count, sorted ascending by avg_response_seconds.
        Only includes qualified authors with at least min_replies replies.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Build message ID -> timestamp map
    msg_timestamps: dict[str, float] = {}
    for msg in messages:
        msg_timestamps[msg.id] = msg.timestamp.timestamp()

    # Collect reply latencies per author
    latencies: dict[str, list[float]] = {}
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.reference is not None:
            original_ts = msg_timestamps.get(msg.reference.message_id)
            if original_ts is not None:
                latency = msg.timestamp.timestamp() - original_ts
                if latency >= 0:  # Sanity check
                    author_id = msg.author.id
                    if author_id not in latencies:
                        latencies[author_id] = []
                    latencies[author_id].append(latency)
                    author_names[author_id] = msg.author.name

    # Calculate averages
    results = []
    for author_id, lats in latencies.items():
        avg_seconds = sum(lats) / len(lats)
        results.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "avg_response_seconds": avg_seconds,
            "reply_count": len(lats),
        })

    # Sort ascending by response time (fastest first)
    results = sorted(results, key=lambda x: x["avg_response_seconds"])

    # Filter by qualified authors
    results = filter_qualified_authors(results, qualified_authors)

    # Filter by min_replies threshold for meaningful average
    return [r for r in results if r["reply_count"] >= min_replies]


def conversation_killers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by count of messages that killed the conversation.

    A message "kills" the conversation if the next message is 4+ hours later.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, kill_count,
        sorted descending by kill_count. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Sort messages by timestamp
    sorted_msgs = sorted(messages, key=lambda m: m.timestamp)

    kill_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for i in range(len(sorted_msgs) - 1):
        current = sorted_msgs[i]
        next_msg = sorted_msgs[i + 1]
        gap = next_msg.timestamp - current.timestamp

        if gap >= SILENCE_GAP_THRESHOLD:
            kill_counts[current.author.id] += 1
            author_names[current.author.id] = current.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "kill_count": count,
        }
        for author_id, count in kill_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def zombie_revivers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by count of messages that revived the conversation.

    A message "revives" the conversation if the previous message was 4+ hours ago.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, revival_count,
        sorted descending by revival_count. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Sort messages by timestamp
    sorted_msgs = sorted(messages, key=lambda m: m.timestamp)

    revival_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for i in range(1, len(sorted_msgs)):
        prev = sorted_msgs[i - 1]
        current = sorted_msgs[i]
        gap = current.timestamp - prev.timestamp

        if gap >= SILENCE_GAP_THRESHOLD:
            revival_counts[current.author.id] += 1
            author_names[current.author.id] = current.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "revival_count": count,
        }
        for author_id, count in revival_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def weekend_vs_weekday(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> list[dict]:
    """Show weekend vs weekday message distribution per user.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for weekday extraction (default: Europe/Moscow)

    Returns:
        List of dicts with author_id, author_name, weekday_count,
        weekend_count, weekend_ratio, sorted descending by weekend_ratio.
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    weekday_counts: Counter[str] = Counter()
    weekend_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        # weekday() returns 0-4 for Mon-Fri, 5-6 for Sat-Sun
        if local_time.weekday() >= 5:
            weekend_counts[author_id] += 1
        else:
            weekday_counts[author_id] += 1

    # Build results for all authors who posted
    all_authors = set(weekday_counts.keys()) | set(weekend_counts.keys())
    results = []
    for author_id in all_authors:
        weekday = weekday_counts.get(author_id, 0)
        weekend = weekend_counts.get(author_id, 0)
        total = weekday + weekend
        ratio = weekend / total if total > 0 else 0.0
        results.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "weekday_count": weekday,
            "weekend_count": weekend,
            "weekend_ratio": ratio,
        })

    results = sorted(results, key=lambda x: x["weekend_ratio"], reverse=True)
    return filter_qualified_authors(results, qualified_authors)


def night_owls_early_birds(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> list[dict]:
    """Categorize users by peak activity hour.

    Categories:
    - night_owl: peak hour 0-4 (midnight to 4:59am)
    - early_bird: peak hour 5-7 (5:00am to 7:59am)
    - regular: peak hour 8-23 (8:00am to 11:59pm)

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for hour extraction (default: Europe/Moscow)

    Returns:
        List of dicts with author_id, author_name, peak_hour, category.
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Count messages per hour per author
    hour_counts: dict[str, Counter[int]] = {}
    author_names: dict[str, str] = {}

    for msg in messages:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        hour = local_time.hour
        if author_id not in hour_counts:
            hour_counts[author_id] = Counter()
        hour_counts[author_id][hour] += 1

    results = []
    for author_id, counts in hour_counts.items():
        # Get peak hour (most common hour)
        peak_hour, _ = counts.most_common(1)[0]

        # Categorize
        if peak_hour in NIGHT_OWL_HOURS:
            category = "night_owl"
        elif peak_hour in EARLY_BIRD_HOURS:
            category = "early_bird"
        else:
            category = "regular"

        results.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "peak_hour": peak_hour,
            "category": category,
        })

    return filter_qualified_authors(results, qualified_authors)


def monthly_trends(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    tz_name: str = DEFAULT_TIMEZONE,
) -> list[dict]:
    """Show message count histogram by month.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        tz_name: IANA timezone name for month extraction (default: Europe/Moscow)

    Returns:
        List of dicts with month (YYYY-MM format), message_count,
        sorted chronologically by month. Only counts messages from qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    month_counts: Counter[str] = Counter()

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        local_time = convert_to_timezone(msg.timestamp, tz_name)
        month_key = local_time.strftime("%Y-%m")
        month_counts[month_key] += 1

    # Sort chronologically
    sorted_months = sorted(month_counts.keys())
    return [
        {
            "month": month,
            "message_count": month_counts[month],
        }
        for month in sorted_months
    ]
