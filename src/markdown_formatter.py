"""Markdown formatter for Discord Wrapped statistics."""
from datetime import datetime


def _format_number(n: int | float) -> str:
    """Format number with thousands separators."""
    if isinstance(n, float):
        return f"{n:,.2f}"
    return f"{n:,}"


def _format_seconds(seconds: float) -> str:
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        mins = seconds / 60
        return f"{mins:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def _format_percent(ratio: float) -> str:
    """Format ratio as percentage."""
    return f"{ratio * 100:.1f}%"


def _medal(rank: int) -> str:
    """Return medal emoji for top 3, empty for others."""
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, "")


def _leaderboard(items: list[dict], value_key: str, value_label: str, top_n: int = 10) -> str:
    """Format a simple leaderboard with author_name and a value."""
    if not items:
        return "_No data_\n"

    lines = []
    for i, item in enumerate(items[:top_n], 1):
        medal = _medal(i)
        name = item["author_name"]
        value = _format_number(item[value_key])
        lines.append(f"{medal} **{name}** — {value} {value_label}")
    return "\n".join(lines) + "\n"


def _bar_chart(data: dict, max_width: int = 20) -> str:
    """Create a simple text bar chart."""
    if not data:
        return "_No data_\n"

    max_val = max(data.values()) if data.values() else 1
    lines = []
    for label, value in data.items():
        bar_len = int((value / max_val) * max_width) if max_val > 0 else 0
        bar = "█" * bar_len
        lines.append(f"`{str(label):>2}` {bar} {_format_number(value)}")
    return "\n".join(lines) + "\n"


def format_markdown(data: dict) -> str:
    """Convert stats JSON to human-readable markdown report."""
    lines = []
    stats = data["stats"]
    config = data["config"]
    guild = data["guild"]
    channel = data["channel"]

    # Header
    lines.append(f"# 📊 Discord Wrapped: {guild['name']}")
    lines.append(f"**Channel:** #{channel['name']}")
    lines.append("")

    # Summary
    dr = stats.get("date_range", {})
    if dr.get("first_message") and dr.get("last_message"):
        first = datetime.fromisoformat(dr["first_message"]).strftime("%b %d, %Y")
        last = datetime.fromisoformat(dr["last_message"]).strftime("%b %d, %Y")
        lines.append(f"*{first} — {last} ({dr['duration_days']} days)*")
    lines.append("")

    # Quick stats box
    tm = stats.get("total_messages", {})
    au = stats.get("active_users", {})
    lines.append("---")
    lines.append(f"**{_format_number(tm.get('total_count', 0))}** messages")
    lines.append(f"**{au.get('qualified_users', 0)}** active members (≥{config['thresholds']['min_messages']} msgs)")
    lines.append("---")
    lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CORE ACTIVITY
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 🏆 Most Active Members")
    lines.append("")
    lines.append("### Messages Sent")
    lines.append(_leaderboard(stats.get("top_posters", []), "count", "messages"))
    lines.append("")

    lines.append("### Words Written")
    lines.append(_leaderboard(stats.get("top_chatters_by_words", []), "word_count", "words"))
    lines.append("")

    # Streaks
    streaks = stats.get("message_streaks", [])
    if streaks:
        lines.append("### Longest Daily Streaks")
        lines.append(_leaderboard(streaks, "streak_days", "consecutive days"))
        lines.append("")

    # Peak day
    peak = stats.get("peak_day")
    if peak:
        peak_date = datetime.fromisoformat(peak["date"]).strftime("%B %d, %Y")
        lines.append(f"**📅 Busiest Day:** {peak_date} with **{_format_number(peak['count'])}** messages")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # TEMPORAL PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## ⏰ When Does the Chat Come Alive?")
    lines.append("")

    # Active hours
    hours_data = stats.get("active_hours", {})
    if hours_data:
        lines.append("### Hourly Activity")
        # Convert string keys to int, sort by hour
        sorted_hours = {int(k): v for k, v in hours_data.items()}
        sorted_hours = dict(sorted(sorted_hours.items()))
        lines.append(_bar_chart(sorted_hours))
        lines.append("")

    # Active days
    days_data = stats.get("active_days", {})
    if days_data:
        lines.append("### Weekly Pattern")
        lines.append(_bar_chart(days_data))
        lines.append("")

    # Monthly trends
    monthly = stats.get("monthly_trends", [])
    if monthly:
        lines.append("### Monthly Activity")
        monthly_dict = {m["month"]: m["message_count"] for m in monthly}
        lines.append(_bar_chart(monthly_dict))
        lines.append("")

    # Night owls
    night_owls = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "night_owl"]
    early_birds = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "early_bird"]
    if night_owls:
        lines.append("### 🦉 Night Owls (peak activity midnight–5am)")
        names = ", ".join(u["author_name"] for u in night_owls[:5])
        lines.append(f"{names}")
        lines.append("")
    if early_birds:
        lines.append("### 🐦 Early Birds (peak activity 5–8am)")
        names = ", ".join(u["author_name"] for u in early_birds[:5])
        lines.append(f"{names}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # EMOJI & REACTIONS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 😄 Emoji & Reactions")
    lines.append("")

    # Top emojis
    emojis = stats.get("top_emojis_used", [])
    if emojis:
        lines.append("### Most Used Emojis")
        emoji_str = " ".join(f"{e['emoji_code']} ({_format_number(e['count'])})" for e in emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Reaction emojis
    react_emojis = stats.get("top_reaction_emojis", [])
    if react_emojis:
        lines.append("### Top Reaction Emojis")
        emoji_str = " ".join(f"{e['emoji_code']} ({_format_number(e['count'])})" for e in react_emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Custom vs unicode
    ratio = stats.get("custom_vs_unicode_ratio", {})
    if ratio.get("total", 0) > 0:
        lines.append(f"**Custom emoji usage:** {_format_percent(ratio['custom_ratio'])} of all emojis")
        lines.append("")

    # Reaction kings
    react_kings = stats.get("reaction_kings", [])
    if react_kings:
        lines.append("### Most Reacted To")
        lines.append(_leaderboard(react_kings, "reaction_count", "reactions received"))
        lines.append("")

    # Reaction givers
    react_givers = stats.get("reaction_givers", [])
    if react_givers:
        lines.append("### Most Generous Reactors")
        lines.append(_leaderboard(react_givers, "reactions_given", "reactions given"))
        lines.append("")

    # Most reacted messages
    reacted_msgs = stats.get("most_reacted_messages", [])
    if reacted_msgs:
        lines.append("### Hall of Fame: Most Reacted Messages")
        for i, msg in enumerate(reacted_msgs[:5], 1):
            medal = _medal(i)
            preview = msg["content_preview"][:60] + "..." if len(msg["content_preview"]) > 60 else msg["content_preview"]
            lines.append(f"{medal} **{msg['author_name']}** ({msg['reaction_count']} reactions)")
            if preview:
                lines.append(f"   > {preview}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # SOCIAL DYNAMICS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 💬 Social Dynamics")
    lines.append("")

    # Mutual admirers (reply pairs)
    mutual = stats.get("mutual_admirers", [])
    if mutual:
        lines.append("### Dynamic Duos (most replies to each other)")
        for i, pair in enumerate(mutual[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} **{pair['user1_name']}** ↔ **{pair['user2_name']}** — {_format_number(pair['total_replies'])} replies")
        lines.append("")

    # Reply pairs (one-directional)
    pairs = stats.get("reply_pairs", [])
    if pairs:
        lines.append("### Top Reply Flows")
        for pair in pairs[:5]:
            lines.append(f"**{pair['replier_name']}** → **{pair['replied_to_name']}**: {_format_number(pair['reply_count'])} times")
        lines.append("")

    # Reply chains
    chains = stats.get("reply_chains", [])
    if chains:
        lines.append("### Longest Reply Chains")
        for chain in chains[:3]:
            lines.append(f"**{chain['chain_length']}** messages deep (started by {chain['root_author_name']})")
        lines.append("")

    # Mention magnets
    magnets = stats.get("mention_magnets", [])
    if magnets:
        lines.append("### Most Mentioned")
        lines.append(_leaderboard(magnets, "mention_count", "mentions"))
        lines.append("")

    # Mention snipers
    snipers = stats.get("mention_snipers", [])
    if snipers:
        lines.append("### Tag-Happy Members")
        lines.append(_leaderboard(snipers, "mention_count", "mentions sent"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # RESPONSE PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## ⚡ Response Patterns")
    lines.append("")

    # Fastest responders
    fast = stats.get("fastest_responders", [])
    if fast:
        lines.append("### Speed Demons (fastest avg reply time)")
        for i, r in enumerate(fast[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} **{r['author_name']}** — {_format_seconds(r['avg_response_seconds'])} avg ({r['reply_count']} replies)")
        lines.append("")

    # Conversation killers
    killers = stats.get("conversation_killers", [])
    if killers:
        lines.append("### Conversation Enders ☠️")
        lines.append("_Messages followed by 4+ hours of silence_")
        lines.append(_leaderboard(killers, "kill_count", "times"))
        lines.append("")

    # Zombie revivers
    revivers = stats.get("zombie_revivers", [])
    if revivers:
        lines.append("### Chat Revivers 🧟")
        lines.append("_First to break 4+ hours of silence_")
        lines.append(_leaderboard(revivers, "revival_count", "times"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # BEHAVIORAL QUIRKS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 🎭 Behavioral Quirks")
    lines.append("")

    # Monologue kings
    monologue = stats.get("monologue_kings", [])
    if monologue:
        lines.append("### Monologue Masters")
        lines.append("_Longest streak of consecutive messages_")
        lines.append(_leaderboard(monologue, "max_streak", "messages in a row"))
        lines.append("")

    # Question askers
    questions = stats.get("question_askers", [])
    if questions:
        lines.append("### The Curious Ones")
        lines.append(_leaderboard(questions, "question_count", "questions asked"))
        lines.append("")

    # Essay writers
    essays = stats.get("essay_writers", [])
    if essays:
        lines.append("### Essay Writers 📝")
        lines.append("_Messages with 50+ words_")
        lines.append(_leaderboard(essays, "essay_count", "essays"))
        lines.append("")

    # One word responders
    one_word = stats.get("one_word_responders", [])
    if one_word:
        lines.append("### One-Word Wonders")
        lines.append(_leaderboard(one_word, "one_word_count", "one-word messages"))
        lines.append("")

    # Capslock enthusiasts
    caps = stats.get("capslock_enthusiasts", [])
    if caps:
        lines.append("### CAPSLOCK ENTHUSIASTS")
        lines.append(_leaderboard(caps, "capslock_count", "LOUD messages"))
        lines.append("")

    # Ghost editors
    editors = stats.get("ghost_editors", [])
    if editors:
        lines.append("### Edit Masters")
        for i, e in enumerate(editors[:5], 1):
            lines.append(f"{_medal(i)} **{e['author_name']}** — {_format_percent(e['edit_ratio'])} edited ({e['edited_count']}/{e['total_messages']})")
        lines.append("")

    # Emoji only posters
    emoji_only = stats.get("emoji_only_posters", [])
    if emoji_only:
        lines.append("### Pure Emoji Energy")
        lines.append(_leaderboard(emoji_only, "emoji_only_count", "emoji-only messages"))
        lines.append("")

    # Self repliers
    self_rep = stats.get("self_repliers", [])
    if self_rep:
        lines.append("### Talking to Themselves")
        lines.append(_leaderboard(self_rep, "self_reply_count", "self-replies"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CONTENT & MEDIA
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 📎 Content & Media")
    lines.append("")

    # Attachment breakdown
    att_bd = stats.get("attachment_breakdown", {})
    if att_bd.get("total", 0) > 0:
        lines.append("### Attachment Breakdown")
        lines.append(f"- 🖼️ Images: {_format_number(att_bd.get('image', 0))}")
        lines.append(f"- 🎬 Videos: {_format_number(att_bd.get('video', 0))}")
        lines.append(f"- 🎭 GIFs: {_format_number(att_bd.get('gif', 0))}")
        lines.append(f"- 📄 Other: {_format_number(att_bd.get('other', 0))}")
        lines.append(f"- **Total: {_format_number(att_bd['total'])}**")
        lines.append("")

    # Top attachment posters
    att_posters = stats.get("top_attachment_posters", [])
    if att_posters:
        lines.append("### Media Sharers")
        lines.append(_leaderboard(att_posters, "attachment_count", "attachments"))
        lines.append("")

    # Link sharers
    link_share = stats.get("link_sharers", [])
    if link_share:
        lines.append("### Link Sharers")
        lines.append(_leaderboard(link_share, "link_count", "links"))
        lines.append("")

    # Top domains
    domains = stats.get("link_domain_breakdown", [])
    if domains:
        lines.append("### Most Shared Domains")
        for d in domains[:10]:
            lines.append(f"- **{d['domain']}**: {_format_number(d['count'])}")
        lines.append("")

    # GIF posters
    gifs = stats.get("gif_posters", [])
    if gifs:
        lines.append("### GIF Enthusiasts")
        lines.append(_leaderboard(gifs, "gif_count", "GIFs"))
        lines.append("")

    # Sticker enthusiasts
    stickers = stats.get("sticker_enthusiasts", [])
    if stickers:
        lines.append("### Sticker Fans")
        lines.append(_leaderboard(stickers, "sticker_count", "stickers"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # LANGUAGE & CONTENT
    # ═══════════════════════════════════════════════════════════════════
    lines.append("## 📖 Language & Words")
    lines.append("")

    # Avg message length
    avg_len = stats.get("avg_message_length", {})
    if avg_len.get("global_avg"):
        lines.append(f"**Average message length:** {avg_len['global_avg']:.1f} words")
        lines.append("")

    # Most used words
    words = stats.get("most_used_words", [])
    if words:
        lines.append("### Most Used Words")
        word_list = ", ".join(f"**{w['word']}** ({_format_number(w['count'])})" for w in words[:15])
        lines.append(word_list)
        lines.append("")

    # Longest messages
    longest = stats.get("longest_messages", [])
    if longest:
        lines.append("### Longest Messages")
        for i, msg in enumerate(longest[:3], 1):
            preview = msg["content_preview"][:50] + "..." if len(msg["content_preview"]) > 50 else msg["content_preview"]
            lines.append(f"{_medal(i)} **{msg['author_name']}** — {msg['word_count']} words")
            lines.append(f"   > {preview}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # SPECIAL ACHIEVEMENTS
    # ═══════════════════════════════════════════════════════════════════

    # Pinned authors
    pinned = stats.get("pinned_authors", [])
    if pinned:
        lines.append("## 📌 Pinned Message Hall of Fame")
        lines.append(_leaderboard(pinned, "pinned_count", "pinned messages"))
        lines.append("")

    # Bot interactions
    bots = stats.get("bot_interactions", [])
    if bots:
        lines.append("## 🤖 Bot Whisperers")
        lines.append(_leaderboard(bots, "interaction_count", "bot interactions"))
        lines.append("")

    # Weekend warriors
    weekend = stats.get("weekend_vs_weekday", [])
    if weekend:
        weekend_warriors = [w for w in weekend if w["weekend_ratio"] > 0.4][:5]
        if weekend_warriors:
            lines.append("## 🌴 Weekend Warriors")
            lines.append("_Highest weekend activity ratio_")
            for w in weekend_warriors:
                lines.append(f"**{w['author_name']}** — {_format_percent(w['weekend_ratio'])} on weekends")
            lines.append("")

    # Duplicate messages
    dupes = stats.get("duplicate_messages", [])
    if dupes:
        lines.append("## 🔁 Copypasta Corner")
        for d in dupes[:3]:
            lines.append(f"**Repeated {d['count']}x** by {d['author_count']} people:")
            lines.append(f"> {d['content_preview']}")
        lines.append("")

    # Footer
    lines.append("---")
    lines.append(f"*Generated with Discord Wrapped • Timezone: {config['timezone']}*")

    return "\n".join(lines)
