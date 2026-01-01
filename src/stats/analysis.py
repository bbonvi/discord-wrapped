"""Content analysis statistics: text analysis of message content."""
import re
from collections import Counter

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
    MIN_BEHAVIOR_INSTANCES,
)

# Emoji pattern for detecting emoji-only content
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

# URL pattern for detecting URL-only content
URL_PATTERN = re.compile(r'https?://[^\s<>"]+')


def _is_emoji_only(content: str) -> bool:
    """Check if content consists only of emoji characters (and whitespace)."""
    if not content or not content.strip():
        return False
    stripped = EMOJI_PATTERN.sub("", content)
    return stripped.strip() == ""


def _is_url_only(content: str) -> bool:
    """Check if content consists only of URLs (and whitespace)."""
    if not content or not content.strip():
        return False
    stripped = URL_PATTERN.sub("", content)
    return stripped.strip() == ""

# Common stopwords to filter from word frequency (English + Russian)
STOPWORDS = {
    # English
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
    # Russian - basic
    "это", "что", "как", "так", "все", "там", "меня", "мне", "уже", "если",
    "вот", "просто", "нет", "тут", "еще", "ещё", "только", "его", "она",
    "они", "был", "было", "были", "быть", "когда", "где", "кто", "чем",
    "или", "для", "при", "без", "под", "над", "между", "через", "после",
    "перед", "потому", "зачем", "почему", "сейчас", "тогда", "здесь",
    "туда", "сюда", "откуда", "куда", "чтобы", "можно", "нужно", "надо",
    "тоже", "также", "очень", "даже", "ведь", "него", "нее", "них", "ним",
    "ней", "нём", "неё", "тебя", "тебе", "тобой", "себя", "себе", "собой",
    "вас", "вам", "вами", "нас", "нам", "нами", "ему", "ими", "свой",
    "своя", "свои", "своё", "мой", "моя", "мои", "моё", "твой", "твоя",
    "твои", "твоё", "наш", "наша", "наши", "наше", "ваш", "ваша", "ваши",
    "ваше", "этот", "эта", "эти", "этого", "этой", "этих", "тот", "того",
    "той", "тех", "какой", "какая", "какие", "какого", "какой", "каких",
    "весь", "вся", "всё", "всех", "всем", "всей", "сам", "сама", "само",
    "сами", "самого", "самой", "самих", "один", "одна", "одно", "одни",
    "два", "три", "много", "мало", "больше", "меньше", "чуть", "про",
    "бы", "ли", "же", "ну", "да", "нет", "ага", "угу", "ок", "окей",
    # Russian - common verbs/adverbs/fillers
    "есть", "будет", "будут", "буду", "будем", "будешь", "будете",
    "вообще", "раз", "потом", "вроде", "лучше", "пока", "кстати",
    "хотя", "либо", "ладно", "типа", "короче", "прям", "прямо",
    "наверное", "возможно", "конечно", "точно", "именно", "особенно",
    "обычно", "иногда", "всегда", "никогда", "часто", "редко",
    "сразу", "снова", "опять", "вместе", "отдельно", "вместо",
    "насчёт", "насчет", "кажется", "получается", "оказывается",
    "нормально", "хорошо", "плохо", "быстро", "медленно",
    "новый", "новая", "новое", "новые", "старый", "старая",
    "другой", "другая", "другое", "другие", "первый", "второй",
    "последний", "следующий", "предыдущий", "такой", "такая", "такое",
    "знаю", "знаешь", "знает", "думаю", "думаешь", "думает",
    "хочу", "хочешь", "хочет", "могу", "можешь", "может",
    "делаю", "делаешь", "делает", "делать", "сделать", "сделал",
    "смотри", "смотрю", "смотришь", "смотреть", "посмотри",
    "говорю", "говоришь", "говорит", "сказал", "сказала",
    "пойду", "пойдёшь", "пойдёт", "пошёл", "пошла", "идти",
    "стал", "стала", "стало", "стали", "стать", "станет",
    "дал", "дала", "дали", "дать", "давай", "давайте",
    "взял", "взяла", "взяли", "взять", "возьму", "возьми",
    "видел", "видела", "видели", "видишь", "вижу", "видно",
    "понял", "поняла", "поняли", "понятно", "понимаю", "понимаешь",
    "написал", "написала", "написали", "написать", "пишу", "пишешь",
    "пришёл", "пришла", "пришли", "прийти", "приду", "придёт",
    "ушёл", "ушла", "ушли", "уйти", "уйду", "уйдёт",
    "нашёл", "нашла", "нашли", "найти", "найду", "найдёт",
    "хотел", "хотела", "хотели", "хотеть",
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
    """Find most frequently used words (excluding stopwords and emotes).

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

    # Collect all custom emote names to filter them out
    emote_names: set[str] = set()
    for msg in messages:
        for emoji in msg.inline_emojis:
            if emoji.name:
                emote_names.add(emoji.name.lower())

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
            if (
                len(clean) >= min_length
                and clean not in STOPWORDS
                and clean.isalpha()
                and clean not in emote_names  # Skip custom emotes
            ):
                word_counter[clean] += 1

    return [
        {"word": word, "count": count}
        for word, count in word_counter.most_common(top_n)
    ]


def duplicate_messages(
    messages: list[Message],
    min_length: int = 50,
    min_authors: int = 2,
    min_instances: int = 2,
    top_n: int = 50,
) -> list[dict]:
    """Find exact duplicate message content posted by multiple authors.

    Filters for meaningful duplicates: long content, multiple authors.
    Excludes emoji-only and URL-only messages.

    Args:
        messages: List of messages to analyze
        min_length: Minimum content length to consider (default: 50 chars)
        min_authors: Minimum unique authors required (default: 2)
        min_instances: Minimum times message must appear (default: 2)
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
        # Skip emoji-only and URL-only messages
        if _is_emoji_only(content) or _is_url_only(content):
            continue
        if content not in content_data:
            content_data[content] = {"count": 0, "authors": set()}
        content_data[content]["count"] += 1
        content_data[content]["authors"].add(msg.author.name)

    # Filter by min_instances and min_authors
    results = [
        {
            "content_preview": content,  # Full content for display
            "count": data["count"],
            "authors": sorted(data["authors"]),
            "author_count": len(data["authors"]),
        }
        for content, data in content_data.items()
        if data["count"] >= min_instances and len(data["authors"]) >= min_authors
    ]

    results = sorted(results, key=lambda x: x["count"], reverse=True)
    return results[:top_n]
