"""Content analysis statistics: text analysis of message content."""
from collections import Counter

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    MIN_BEHAVIOR_INSTANCES,
)

# Common stopwords to filter from word frequency
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "is", "it", "be", "are", "was", "were", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "can", "this", "that", "these", "those",
    "i", "you", "he", "she", "we", "they", "me", "him", "her", "us", "them",
    "my", "your", "his", "its", "our", "their", "what", "which", "who",
    "with", "as", "by", "from", "up", "about", "into", "through", "during",
    "before", "after", "above", "below", "between", "out", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "each", "few", "more", "most", "other",
    "some", "such", "no", "not", "only", "own", "same", "so", "than", "too",
    "very", "just", "now", "also", "if", "any", "because", "even", "while",
}


def avg_message_length(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> dict:
    """Calculate average message length (word count) per author and globally.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        Dict with 'per_author' (list of author stats sorted by avg_words desc)
        and 'global_avg' (average across all qualified messages).
    """
    if not messages:
        return {"per_author": [], "global_avg": 0.0}

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    word_counts: dict[str, list[int]] = {}
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        count = len(msg.content.split()) if msg.content else 0
        if author_id not in word_counts:
            word_counts[author_id] = []
        word_counts[author_id].append(count)

    per_author = []
    all_words = []
    for author_id, counts in word_counts.items():
        avg = sum(counts) / len(counts) if counts else 0.0
        per_author.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "avg_words": avg,
            "total_words": sum(counts),
            "message_count": len(counts),
        })
        all_words.extend(counts)

    per_author = sorted(per_author, key=lambda x: x["avg_words"], reverse=True)
    global_avg = sum(all_words) / len(all_words) if all_words else 0.0

    return {"per_author": per_author, "global_avg": global_avg}


def longest_messages(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 10,
) -> list[dict]:
    """Find messages with highest word count.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        top_n: Number of results to return (default: 10)

    Returns:
        List of dicts with message_id, author_id, author_name, word_count,
        content_preview (first 100 chars), sorted descending by word_count.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    results = []
    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        word_count = len(msg.content.split()) if msg.content else 0
        if word_count > 0:
            results.append({
                "message_id": msg.id,
                "author_id": msg.author.id,
                "author_name": msg.author.name,
                "word_count": word_count,
                "content_preview": (msg.content[:100] + "...") if len(msg.content) > 100 else msg.content,
            })

    results = sorted(results, key=lambda x: x["word_count"], reverse=True)
    return results[:top_n]


def most_used_words(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
    min_length: int = 3,
) -> list[dict]:
    """Find most frequently used words (excluding stopwords).

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.
        top_n: Number of results to return (default: 50)
        min_length: Minimum word length to include (default: 3)

    Returns:
        List of dicts with word, count, sorted descending by count.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    word_counter: Counter[str] = Counter()

    for msg in messages:
        if msg.author.id not in qualified_authors:
            continue
        if not msg.content:
            continue
        # Tokenize: lowercase, split on whitespace, strip punctuation
        for word in msg.content.lower().split():
            # Strip common punctuation
            clean = word.strip(".,!?;:\"'()[]{}<>-_")
            if len(clean) >= min_length and clean not in STOPWORDS and clean.isalpha():
                word_counter[clean] += 1

    return [
        {"word": word, "count": count}
        for word, count in word_counter.most_common(top_n)
    ]


def duplicate_messages(
    messages: list[Message],
    min_length: int = 100,
    min_authors: int = 2,
    top_n: int = 50,
) -> list[dict]:
    """Find exact duplicate message content posted by multiple authors.

    Filters for meaningful duplicates: long content, multiple authors.

    Args:
        messages: List of messages to analyze
        min_length: Minimum content length to consider (default: 100 chars)
        min_authors: Minimum unique authors required (default: 2)
        top_n: Number of results to return (default: 50)

    Returns:
        List of dicts with content_preview, count, authors (list of author names),
        author_count, sorted descending by count.
    """
    if not messages:
        return []

    content_data: dict[str, dict] = {}  # content -> {count, authors}

    for msg in messages:
        if not msg.content or len(msg.content) < min_length:
            continue
        content = msg.content.strip()
        if content not in content_data:
            content_data[content] = {"count": 0, "authors": set()}
        content_data[content]["count"] += 1
        content_data[content]["authors"].add(msg.author.name)

    # Filter: ≥3 instances AND ≥min_authors unique authors
    results = [
        {
            "content_preview": content[:100] + ("..." if len(content) > 100 else ""),
            "count": data["count"],
            "authors": sorted(data["authors"]),
            "author_count": len(data["authors"]),
        }
        for content, data in content_data.items()
        if data["count"] >= MIN_BEHAVIOR_INSTANCES and len(data["authors"]) >= min_authors
    ]

    results = sorted(results, key=lambda x: x["count"], reverse=True)
    return results[:top_n]
