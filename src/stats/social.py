"""Social graph statistics: interaction patterns between users."""
from collections import Counter

from src.models import Message
from src.thresholds import (
    get_qualified_authors,
    filter_qualified_authors,
)


def reply_pairs(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
) -> list[dict]:
    """Count reply interactions between user pairs.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold. At least one user
                          in the pair must be qualified.

    Returns:
        List of dicts with replier_id, replier_name, replied_to_id, replied_to_name,
        reply_count, sorted descending by reply_count.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Build message ID -> author mapping
    msg_authors: dict[str, tuple[str, str]] = {}  # msg_id -> (author_id, author_name)
    for msg in messages:
        msg_authors[msg.id] = (msg.author.id, msg.author.name)

    # Count reply pairs
    pair_counts: Counter[tuple[str, str, str, str]] = Counter()

    for msg in messages:
        if msg.reference is not None:
            replied_author = msg_authors.get(msg.reference.message_id)
            if replied_author is not None:
                replier_id = msg.author.id
                replier_name = msg.author.name
                replied_id, replied_name = replied_author
                # Skip self-replies for pair stats
                if replier_id != replied_id:
                    pair_counts[(replier_id, replier_name, replied_id, replied_name)] += 1

    results = [
        {
            "replier_id": pair[0],
            "replier_name": pair[1],
            "replied_to_id": pair[2],
            "replied_to_name": pair[3],
            "reply_count": count,
        }
        for pair, count in pair_counts.most_common()
    ]

    # Filter: at least one user in pair must be qualified
    filtered = [
        r for r in results
        if r["replier_id"] in qualified_authors or r["replied_to_id"] in qualified_authors
    ]
    return filtered[:top_n]


def reply_chains(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 20,
) -> list[dict]:
    """Find longest reply chains.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with chain_length, root_message_id, root_author_id,
        root_author_name, sorted descending by chain_length. Only includes
        chains where root author is qualified.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Build msg_id -> parent_msg_id mapping
    parent_map: dict[str, str] = {}
    msg_authors: dict[str, tuple[str, str]] = {}

    for msg in messages:
        msg_authors[msg.id] = (msg.author.id, msg.author.name)
        if msg.reference is not None:
            parent_map[msg.id] = msg.reference.message_id

    # For each message, trace back to root and compute chain length
    # chain_length = number of messages in chain (including root)
    def get_chain_root_and_length(msg_id: str, max_depth: int = 10000) -> tuple[str, int]:
        """Trace to root, return (root_id, chain_length)."""
        chain = [msg_id]
        current = msg_id
        depth = 0
        while current in parent_map and depth < max_depth:
            current = parent_map[current]
            chain.append(current)
            depth += 1
        # Root is the last element
        return chain[-1], len(chain)

    # Find chains starting from messages that have replies
    # Group by root and find max chain length
    root_chains: dict[str, int] = {}  # root_id -> max chain length

    for msg in messages:
        if msg.reference is not None:
            root_id, length = get_chain_root_and_length(msg.id)
            if root_id not in root_chains or length > root_chains[root_id]:
                root_chains[root_id] = length

    results = []
    for root_id, chain_length in root_chains.items():
        if root_id in msg_authors:
            author_id, author_name = msg_authors[root_id]
            results.append({
                "chain_length": chain_length,
                "root_message_id": root_id,
                "root_author_id": author_id,
                "root_author_name": author_name,
            })

    results = sorted(results, key=lambda x: x["chain_length"], reverse=True)
    filtered = [r for r in results if r["root_author_id"] in qualified_authors]
    return filtered[:top_n]


def mention_magnets(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by mentions received.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, mention_count,
        sorted descending by mention_count. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    mention_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        for mention in msg.mentions:
            mention_counts[mention.id] += 1
            author_names[mention.id] = mention.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "mention_count": count,
        }
        for author_id, count in mention_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def mention_snipers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Rank users by mentions given.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, mention_count,
        sorted descending by mention_count. Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    mention_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        if msg.mentions:
            mention_counts[msg.author.id] += len(msg.mentions)
            author_names[msg.author.id] = msg.author.name

    results = [
        {
            "author_id": author_id,
            "author_name": author_names[author_id],
            "mention_count": count,
        }
        for author_id, count in mention_counts.most_common()
    ]

    return filter_qualified_authors(results, qualified_authors)


def mutual_admirers(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
    top_n: int = 50,
) -> list[dict]:
    """Find pairs with bidirectional reply interactions.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold. At least one user
                          in the pair must be qualified.

    Returns:
        List of dicts with user1_id, user1_name, user2_id, user2_name,
        user1_to_user2, user2_to_user1, total_replies. Sorted descending
        by total_replies.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Build message ID -> author mapping
    msg_authors: dict[str, tuple[str, str]] = {}
    for msg in messages:
        msg_authors[msg.id] = (msg.author.id, msg.author.name)

    # Count directional replies
    directional: Counter[tuple[str, str]] = Counter()  # (from_id, to_id) -> count
    names: dict[str, str] = {}

    for msg in messages:
        if msg.reference is not None:
            replied_author = msg_authors.get(msg.reference.message_id)
            if replied_author is not None:
                from_id = msg.author.id
                to_id = replied_author[0]
                names[from_id] = msg.author.name
                names[to_id] = replied_author[1]
                if from_id != to_id:  # Skip self-replies
                    directional[(from_id, to_id)] += 1

    # Find bidirectional pairs
    seen_pairs: set[tuple[str, str]] = set()
    results = []

    for (from_id, to_id), count in directional.items():
        # Canonical pair (smaller id first)
        pair = (min(from_id, to_id), max(from_id, to_id))
        if pair in seen_pairs:
            continue

        reverse_count = directional.get((to_id, from_id), 0)
        if reverse_count > 0:  # Bidirectional
            seen_pairs.add(pair)
            user1_id, user2_id = pair
            results.append({
                "user1_id": user1_id,
                "user1_name": names[user1_id],
                "user2_id": user2_id,
                "user2_name": names[user2_id],
                "user1_to_user2": directional.get((user1_id, user2_id), 0),
                "user2_to_user1": directional.get((user2_id, user1_id), 0),
                "total_replies": directional.get((user1_id, user2_id), 0) + directional.get((user2_id, user1_id), 0),
            })

    results = sorted(results, key=lambda x: x["total_replies"], reverse=True)

    # Filter: at least one user must be qualified
    filtered = [
        r for r in results
        if r["user1_id"] in qualified_authors or r["user2_id"] in qualified_authors
    ]
    return filtered[:top_n]


def ignored_messages(
    messages: list[Message],
    qualified_authors: set[str] | None = None,
) -> list[dict]:
    """Count messages that received no reactions and no replies.

    Args:
        messages: List of messages to analyze
        qualified_authors: Set of author IDs to include. If None, computes from
                          messages using activity threshold.

    Returns:
        List of dicts with author_id, author_name, ignored_count, total_messages,
        ignored_ratio, sorted descending by ignored_count.
        Only includes qualified authors.
    """
    if not messages:
        return []

    if qualified_authors is None:
        qualified_authors = get_qualified_authors(messages)

    # Find messages that got replies
    replied_to: set[str] = set()
    for msg in messages:
        if msg.reference is not None:
            replied_to.add(msg.reference.message_id)

    # Count ignored messages per author
    ignored_counts: Counter[str] = Counter()
    total_counts: Counter[str] = Counter()
    author_names: dict[str, str] = {}

    for msg in messages:
        author_id = msg.author.id
        author_names[author_id] = msg.author.name
        total_counts[author_id] += 1

        has_reactions = bool(msg.reactions and sum(r.count for r in msg.reactions) > 0)
        got_reply = msg.id in replied_to

        if not has_reactions and not got_reply:
            ignored_counts[author_id] += 1

    results = []
    for author_id in total_counts:
        ignored = ignored_counts.get(author_id, 0)
        total = total_counts[author_id]
        results.append({
            "author_id": author_id,
            "author_name": author_names[author_id],
            "ignored_count": ignored,
            "total_messages": total,
            "ignored_ratio": ignored / total if total > 0 else 0.0,
        })

    results = sorted(results, key=lambda x: x["ignored_count"], reverse=True)
    return filter_qualified_authors(results, qualified_authors)
