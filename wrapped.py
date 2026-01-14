#!/usr/bin/env python3
"""Discord Wrapped CLI - Generate wrapped statistics from Discord export."""
import argparse
import json
import sys
from pathlib import Path

from src.parser import parse_export
from src.thresholds import (
    get_qualified_authors,
    MIN_MESSAGES,
    MIN_BEHAVIOR_INSTANCES,
    MIN_REPLIES,
    DEFAULT_TIMEZONE,
)
from src.stats.core import (
    top_posters,
    top_chatters_by_words,
    active_hours,
    active_days,
    peak_day,
    message_streaks,
)
from src.stats.emoji import (
    top_emojis_used,
    top_reaction_emojis,
    most_reacted_messages,
    reaction_kings,
    reaction_givers,
    custom_vs_unicode_ratio,
)
from src.stats.content import (
    top_attachment_posters,
    attachment_breakdown,
    gif_posters,
    sticker_enthusiasts,
    link_sharers,
    link_domain_breakdown,
    pinned_authors,
)
from src.stats.behavioral import (
    emoji_only_posters,
    one_word_responders,
    essay_writers,
    question_askers,
    capslock_enthusiasts,
    ghost_editors,
    late_editors,
    monologue_kings,
    self_repliers,
    attachment_only_posts,
)
from src.stats.temporal import (
    fastest_responders,
    conversation_killers,
    zombie_revivers,
    weekend_vs_weekday,
    night_owls_early_birds,
    monthly_trends,
)
from src.stats.social import (
    reply_pairs,
    reply_chains,
    mention_magnets,
    mention_snipers,
    mutual_admirers,
    ignored_messages,
)
from src.stats.analysis import (
    avg_message_length,
    longest_messages,
    most_used_words,
    duplicate_messages,
)
from src.stats.meta import (
    bot_interactions,
    sticker_collectors,
    total_messages,
    active_users,
    date_range,
)
from src.markdown_formatter import format_markdown


def log(message: str, quiet: bool = False) -> None:
    """Log message to stderr unless quiet mode."""
    if not quiet:
        print(message, file=sys.stderr)


def compute_all_stats(messages, qualified_authors: set[str], tz_name: str, quiet: bool) -> dict:
    """Compute all 50 stats and return as dict."""
    stats = {}

    # Core Activity Stats (6)
    log("Computing core activity stats...", quiet)
    stats["top_posters"] = top_posters(messages, qualified_authors=qualified_authors)
    stats["top_chatters_by_words"] = top_chatters_by_words(messages, qualified_authors=qualified_authors)
    stats["active_hours"] = active_hours(messages, qualified_authors=qualified_authors, tz_name=tz_name)
    stats["active_days"] = active_days(messages, qualified_authors=qualified_authors, tz_name=tz_name)
    stats["peak_day"] = peak_day(messages, qualified_authors=qualified_authors, tz_name=tz_name)
    stats["message_streaks"] = message_streaks(messages, qualified_authors=qualified_authors, tz_name=tz_name)

    # Emoji & Reactions Stats (6)
    log("Computing emoji & reaction stats...", quiet)
    stats["top_emojis_used"] = top_emojis_used(messages, qualified_authors=qualified_authors)
    stats["top_reaction_emojis"] = top_reaction_emojis(messages, qualified_authors=qualified_authors)
    stats["most_reacted_messages"] = most_reacted_messages(messages, qualified_authors=qualified_authors)
    stats["reaction_kings"] = reaction_kings(messages, qualified_authors=qualified_authors)
    stats["reaction_givers"] = reaction_givers(messages, qualified_authors=qualified_authors)
    stats["custom_vs_unicode_ratio"] = custom_vs_unicode_ratio(messages, qualified_authors=qualified_authors)

    # Content Types Stats (7)
    log("Computing content type stats...", quiet)
    stats["top_attachment_posters"] = top_attachment_posters(messages, qualified_authors=qualified_authors)
    stats["attachment_breakdown"] = attachment_breakdown(messages, qualified_authors=qualified_authors)
    stats["gif_posters"] = gif_posters(messages)  # Rare behavior, no qualified_authors
    stats["sticker_enthusiasts"] = sticker_enthusiasts(messages)  # Rare behavior
    stats["link_sharers"] = link_sharers(messages, qualified_authors=qualified_authors)
    stats["link_domain_breakdown"] = link_domain_breakdown(messages, qualified_authors=qualified_authors)
    stats["pinned_authors"] = pinned_authors(messages)  # Rare behavior

    # Behavioral Patterns Stats (10)
    log("Computing behavioral pattern stats...", quiet)
    stats["emoji_only_posters"] = emoji_only_posters(messages)  # Rare behavior
    stats["one_word_responders"] = one_word_responders(messages, qualified_authors=qualified_authors)
    stats["essay_writers"] = essay_writers(messages)  # Rare behavior
    stats["question_askers"] = question_askers(messages, qualified_authors=qualified_authors)
    stats["capslock_enthusiasts"] = capslock_enthusiasts(messages, qualified_authors=qualified_authors)
    stats["ghost_editors"] = ghost_editors(messages, qualified_authors=qualified_authors)
    stats["late_editors"] = late_editors(messages)  # Rare behavior
    stats["monologue_kings"] = monologue_kings(messages, qualified_authors=qualified_authors)
    stats["self_repliers"] = self_repliers(messages)  # Rare behavior
    stats["attachment_only_posts"] = attachment_only_posts(messages)  # Rare behavior

    # Temporal Patterns Stats (6)
    log("Computing temporal pattern stats...", quiet)
    stats["fastest_responders"] = fastest_responders(messages, qualified_authors=qualified_authors)
    stats["conversation_killers"] = conversation_killers(messages, qualified_authors=qualified_authors)
    stats["zombie_revivers"] = zombie_revivers(messages, qualified_authors=qualified_authors)
    stats["weekend_vs_weekday"] = weekend_vs_weekday(messages, qualified_authors=qualified_authors, tz_name=tz_name)
    stats["night_owls_early_birds"] = night_owls_early_birds(messages, qualified_authors=qualified_authors, tz_name=tz_name)
    stats["monthly_trends"] = monthly_trends(messages, qualified_authors=qualified_authors, tz_name=tz_name)

    # Social Graph Stats (6)
    log("Computing social graph stats...", quiet)
    stats["reply_pairs"] = reply_pairs(messages, qualified_authors=qualified_authors)
    stats["reply_chains"] = reply_chains(messages, qualified_authors=qualified_authors)
    stats["mention_magnets"] = mention_magnets(messages, qualified_authors=qualified_authors)
    stats["mention_snipers"] = mention_snipers(messages, qualified_authors=qualified_authors)
    stats["mutual_admirers"] = mutual_admirers(messages, qualified_authors=qualified_authors)
    stats["ignored_messages"] = ignored_messages(messages, qualified_authors=qualified_authors)

    # Content Analysis Stats (4)
    log("Computing content analysis stats...", quiet)
    stats["avg_message_length"] = avg_message_length(messages, qualified_authors=qualified_authors)
    stats["longest_messages"] = longest_messages(messages, qualified_authors=qualified_authors)
    stats["most_used_words"] = most_used_words(messages, qualified_authors=qualified_authors)
    stats["duplicate_messages"] = duplicate_messages(messages)  # Rare behavior

    # Meta Stats (5)
    log("Computing meta stats...", quiet)
    stats["bot_interactions"] = bot_interactions(messages, qualified_authors=qualified_authors)
    stats["sticker_collectors"] = sticker_collectors(messages)  # Rare behavior
    stats["total_messages"] = total_messages(messages, qualified_authors=qualified_authors)
    stats["active_users"] = active_users(messages, qualified_authors=qualified_authors)
    stats["date_range"] = date_range(messages, qualified_authors=qualified_authors)

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Generate Discord Wrapped statistics from export JSON."
    )
    parser.add_argument("input", type=Path, help="Path to Discord export JSON file")
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("wrapped_results.json"),
        help="Output file path (default: wrapped_results.json)"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output"
    )
    parser.add_argument(
        "--timezone",
        type=str,
        default=DEFAULT_TIMEZONE,
        help=f"Timezone for time-based stats (default: {DEFAULT_TIMEZONE})"
    )
    parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["json", "markdown", "both"],
        default="json",
        help="Output format: json, markdown, or both (default: json)"
    )
    parser.add_argument(
        "--lang",
        type=str,
        choices=["en", "ru"],
        default="en",
        help="Output language for markdown: en (English) or ru (Russian) (default: en)"
    )

    args = parser.parse_args()

    # Load and parse export
    log(f"Loading {args.input}...", args.quiet)
    if not args.input.exists():
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    export_data = parse_export(raw_data)
    messages = export_data.messages
    log(f"Loaded {len(messages):,} messages", args.quiet)

    # Calculate qualified authors
    log("Calculating qualified authors...", args.quiet)
    qualified_authors = get_qualified_authors(messages)
    log(f"Found {len(qualified_authors)} qualified authors (≥{MIN_MESSAGES} messages)", args.quiet)

    # Compute all stats
    stats = compute_all_stats(messages, qualified_authors, args.timezone, args.quiet)

    # Build output
    output = {
        "config": {
            "timezone": args.timezone,
            "thresholds": {
                "min_messages": MIN_MESSAGES,
                "min_behavior_instances": MIN_BEHAVIOR_INSTANCES,
                "min_replies": MIN_REPLIES,
            },
            "qualified_authors_count": len(qualified_authors),
            "total_messages": len(messages),
        },
        "guild": {
            "id": export_data.guild.id,
            "name": export_data.guild.name,
        },
        "channel": {
            "id": export_data.channel.id,
            "name": export_data.channel.name,
        },
        "stats": stats,
    }

    # Write output
    output_format = args.format
    json_path = args.output
    md_path = args.output.with_suffix(".md")

    if output_format in ("json", "both"):
        log(f"Writing JSON to {json_path}...", args.quiet)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

    if output_format in ("markdown", "both"):
        log(f"Writing Markdown to {md_path}...", args.quiet)
        markdown_content = format_markdown(output, lang=args.lang)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(markdown_content)

    log("Done!", args.quiet)


if __name__ == "__main__":
    main()
