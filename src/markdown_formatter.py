"""Markdown formatter for Discord Wrapped statistics."""
from datetime import datetime

from .translations import (
    Lang,
    get_text,
    get_month,
    get_weekday,
    get_time_unit,
)


def _format_date(dt: datetime, lang: Lang) -> str:
    """Format date in localized format: '15 June 2024' or '15 июня 2024'."""
    return f"{dt.day} {get_month(dt.month, lang)} {dt.year}"


def _format_number(n: int | float) -> str:
    """Format number with thousands separators."""
    if isinstance(n, float):
        return f"{n:,.2f}".replace(",", " ").replace(".", ",")
    return f"{n:,}".replace(",", " ")


def _format_seconds(seconds: float, lang: Lang) -> str:
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.1f} {get_time_unit('sec', lang)}"
    elif seconds < 3600:
        mins = seconds / 60
        return f"{mins:.1f} {get_time_unit('min', lang)}"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} {get_time_unit('hour', lang)}"


def _format_percent(ratio: float) -> str:
    """Format ratio as percentage."""
    return f"{ratio * 100:.1f}%"


def _medal(rank: int) -> str:
    """Return medal emoji for top 3, empty for others."""
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, "")


def _mention(author_id: str) -> str:
    """Format Discord user mention."""
    return f"<@{author_id}>"


def _emoji(e: dict) -> str:
    """Format emoji for Discord display."""
    if e.get("is_custom") and e.get("emoji_id"):
        prefix = "a" if e.get("is_animated") else ""
        return f"<{prefix}:{e['emoji_name']}:{e['emoji_id']}>"
    return e["emoji_code"]


def _leaderboard(items: list[dict], value_key: str, value_label: str, lang: Lang, top_n: int = 5) -> str:
    """Format a simple leaderboard with Discord mentions."""
    if not items:
        return f"_{get_text('no_data', lang)}_\n"

    lines = []
    for i, item in enumerate(items[:top_n], 1):
        medal = _medal(i)
        mention = _mention(item["author_id"])
        value = _format_number(item[value_key])
        lines.append(f"{medal} {mention} — {value} {value_label}")
    return "\n".join(lines) + "\n"


def _bar_chart(data: dict, lang: Lang, max_width: int = 12) -> str:
    """Create a simple text bar chart."""
    if not data:
        return f"_{get_text('no_data', lang)}_\n"

    max_val = max(data.values()) if data.values() else 1
    lines = []
    for label, value in data.items():
        bar_len = int((value / max_val) * max_width) if max_val > 0 else 0
        bar = "▪" * bar_len
        # Translate weekday names if present
        display_label = get_weekday(label, lang) if isinstance(label, str) else label
        if isinstance(display_label, str) and len(display_label) > 2:
            lines.append(f"`{display_label}` {bar} {_format_number(value)}")
        else:
            lines.append(f"`{str(label):>2}` {bar} {_format_number(value)}")
    return "\n".join(lines) + "\n"


def format_markdown(data: dict, lang: Lang = "en") -> str:
    """Convert stats JSON to human-readable markdown report.

    Args:
        data: Stats dictionary from compute_all_stats
        lang: Language code ('en' or 'ru'), defaults to 'en'
    """
    t = lambda key: get_text(key, lang)
    lines = []
    stats = data["stats"]
    config = data["config"]
    guild = data["guild"]
    channel = data["channel"]

    # Header
    lines.append(f"# 📊 Discord Wrapped: {guild['name']}")
    lines.append(f"**{t('channel')}:** #{channel['name']}")
    lines.append("")

    # Summary
    dr = stats.get("date_range", {})
    if dr.get("first_message") and dr.get("last_message"):
        first = _format_date(datetime.fromisoformat(dr["first_message"]), lang)
        last = _format_date(datetime.fromisoformat(dr["last_message"]), lang)
        lines.append(f"*{first} — {last} ({dr['duration_days']} {t('days')})*")
    lines.append("")

    # Quick stats box
    tm = stats.get("total_messages", {})
    au = stats.get("active_users", {})
    lines.append("---")
    lines.append(f"**{_format_number(tm.get('total_count', 0))}** {t('messages')}")
    lines.append(f"**{au.get('qualified_users', 0)}** {t('active_participants')} (≥{config['thresholds']['min_messages']} {t('messages')})")
    lines.append("---")
    lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CORE ACTIVITY
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 🏆 {t('most_active_members')}")
    lines.append("")
    lines.append(f"### {t('messages_sent')}")
    lines.append(_leaderboard(stats.get("top_posters", []), "count", t('messages'), lang))
    lines.append("")

    lines.append(f"### {t('words_written')}")
    lines.append(_leaderboard(stats.get("top_chatters_by_words", []), "word_count", t('words'), lang))
    lines.append("")

    # Streaks
    streaks = stats.get("message_streaks", [])
    if streaks:
        lines.append(f"### {t('longest_activity_streaks')}")
        lines.append(_leaderboard(streaks, "streak_days", t('days_in_a_row'), lang))
        lines.append("")

    # Peak day
    peak = stats.get("peak_day")
    if peak:
        peak_date = _format_date(datetime.fromisoformat(peak["date"]), lang)
        lines.append(f"**📅 {t('most_active_day')}:** {peak_date} — **{_format_number(peak['count'])}** {t('messages')}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # TEMPORAL PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## ⏰ {t('when_chat_comes_alive')}")
    lines.append("")

    # Active hours
    hours_data = stats.get("active_hours", {})
    if hours_data:
        lines.append(f"### {t('activity_by_hour')}")
        # Convert string keys to int, sort by hour
        sorted_hours = {int(k): v for k, v in hours_data.items()}
        sorted_hours = dict(sorted(sorted_hours.items()))
        lines.append(_bar_chart(sorted_hours, lang))
        lines.append("")

    # Active days
    days_data = stats.get("active_days", {})
    if days_data:
        lines.append(f"### {t('activity_by_weekday')}")
        lines.append(_bar_chart(days_data, lang))
        lines.append("")

    # Monthly trends
    monthly = stats.get("monthly_trends", [])
    if monthly:
        lines.append(f"### {t('activity_by_month')}")
        monthly_dict = {m["month"]: m["message_count"] for m in monthly}
        lines.append(_bar_chart(monthly_dict, lang))
        lines.append("")

    # Night owls
    night_owls = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "night_owl"]
    early_birds = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "early_bird"]
    if night_owls:
        lines.append(f"### 🦉 {t('night_owls')}")
        mentions = ", ".join(_mention(u["author_id"]) for u in night_owls[:5])
        lines.append(mentions)
        lines.append("")
    if early_birds:
        lines.append(f"### 🐦 {t('early_birds')}")
        mentions = ", ".join(_mention(u["author_id"]) for u in early_birds[:5])
        lines.append(mentions)
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # EMOJI & REACTIONS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 😄 {t('emoji_and_reactions')}")
    lines.append("")

    # Top emojis
    emojis = stats.get("top_emojis_used", [])
    if emojis:
        lines.append(f"### {t('most_popular_emojis')}")
        emoji_str = " ".join(f"{_emoji(e)} ({_format_number(e['count'])})" for e in emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Reaction emojis
    react_emojis = stats.get("top_reaction_emojis", [])
    if react_emojis:
        lines.append(f"### {t('most_popular_reactions')}")
        emoji_str = " ".join(f"{_emoji(e)} ({_format_number(e['count'])})" for e in react_emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Custom vs unicode
    ratio = stats.get("custom_vs_unicode_ratio", {})
    if ratio.get("total", 0) > 0:
        lines.append(f"**{t('custom_emojis')}:** {_format_percent(ratio['custom_ratio'])} {t('of_all_emojis')}")
        lines.append("")

    # Reaction kings
    react_kings = stats.get("reaction_kings", [])
    if react_kings:
        lines.append(f"### {t('most_reactions_received')}")
        lines.append(_leaderboard(react_kings, "reaction_count", t('reactions'), lang))
        lines.append("")

    # Reaction givers
    react_givers = stats.get("reaction_givers", [])
    if react_givers:
        lines.append(f"### {t('generous_reactors')}")
        lines.append(_leaderboard(react_givers, "reactions_given", t('reactions_given'), lang))
        lines.append("")

    # Most reacted messages
    reacted_msgs = stats.get("most_reacted_messages", [])
    if reacted_msgs:
        lines.append(f"### {t('hall_of_fame_most_reacted')}")
        for i, msg in enumerate(reacted_msgs[:5], 1):
            medal = _medal(i)
            msg_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['message_id']}"
            lines.append(f"{medal} {_mention(msg['author_id'])} ({msg['reaction_count']} {t('reactions')}) — {msg_url}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # SOCIAL DYNAMICS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 💬 {t('social_dynamics')}")
    lines.append("")

    # Mutual admirers (reply pairs)
    mutual = stats.get("mutual_admirers", [])
    if mutual:
        lines.append(f"### {t('best_friends')}")
        for i, pair in enumerate(mutual[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} {_mention(pair['user1_id'])} ↔ {_mention(pair['user2_id'])} — {_format_number(pair['total_replies'])} {t('replies')}")
        lines.append("")

    # Reply pairs (one-directional)
    pairs = stats.get("reply_pairs", [])
    if pairs:
        lines.append(f"### {t('who_replies_to_whom')}")
        for pair in pairs[:5]:
            lines.append(f"{_mention(pair['replier_id'])} → {_mention(pair['replied_to_id'])}: {_format_number(pair['reply_count'])} {t('times')}")
        lines.append("")

    # Reply chains
    chains = stats.get("reply_chains", [])
    if chains:
        lines.append(f"### {t('longest_reply_chains')}")
        for chain in chains[:5]:
            chain_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{chain['root_message_id']}"
            lines.append(f"**{chain['chain_length']}** {t('messages_started_by')} {_mention(chain['root_author_id'])}) — {chain_url}")
        lines.append("")

    # Mention magnets
    magnets = stats.get("mention_magnets", [])
    if magnets:
        lines.append(f"### {t('most_mentioned')}")
        lines.append(_leaderboard(magnets, "mention_count", t('mentions'), lang))
        lines.append("")

    # Mention snipers
    snipers = stats.get("mention_snipers", [])
    if snipers:
        lines.append(f"### {t('mention_enthusiasts')}")
        lines.append(_leaderboard(snipers, "mention_count", t('mentions_sent'), lang))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # RESPONSE PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## ⚡ {t('response_speed')}")
    lines.append("")

    # Fastest responders
    fast = stats.get("fastest_responders", [])
    if fast:
        lines.append(f"### {t('lightning_fast_responders')}")
        for i, r in enumerate(fast[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} {_mention(r['author_id'])} — {_format_seconds(r['avg_response_seconds'], lang)} {t('on_average')} ({r['reply_count']} {t('replies')})")
        lines.append("")

    # Conversation killers
    killers = stats.get("conversation_killers", [])
    if killers:
        lines.append(f"### {t('conversation_killers')} ☠️")
        lines.append(f"_{t('conversation_killers_desc')}_")
        lines.append(_leaderboard(killers, "kill_count", t('times'), lang))
        lines.append("")

    # Zombie revivers
    revivers = stats.get("zombie_revivers", [])
    if revivers:
        lines.append(f"### {t('chat_revivers')} 🧟")
        lines.append(f"_{t('chat_revivers_desc')}_")
        lines.append(_leaderboard(revivers, "revival_count", t('times'), lang))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # BEHAVIORAL QUIRKS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 🎭 {t('behavioral_quirks')}")
    lines.append("")

    # Monologue kings
    monologue = stats.get("monologue_kings", [])
    if monologue:
        lines.append(f"### {t('monologue_masters')}")
        lines.append(f"_{t('monologue_masters_desc')}_")
        lines.append(_leaderboard(monologue, "max_streak", t('messages_in_a_row'), lang))
        lines.append("")

    # Question askers
    questions = stats.get("question_askers", [])
    if questions:
        lines.append(f"### {t('curious_ones')}")
        lines.append(_leaderboard(questions, "question_count", t('questions'), lang))
        lines.append("")

    # Essay writers
    essays = stats.get("essay_writers", [])
    if essays:
        lines.append(f"### {t('essay_writers')} 📝")
        lines.append(f"_{t('essay_writers_desc')}_")
        lines.append(_leaderboard(essays, "essay_count", t('essays'), lang))
        lines.append("")

    # One word responders
    one_word = stats.get("one_word_responders", [])
    if one_word:
        lines.append(f"### {t('laconic_ones')}")
        lines.append(_leaderboard(one_word, "one_word_count", t('one_word_messages'), lang))
        lines.append("")

    # Capslock enthusiasts
    caps = stats.get("capslock_enthusiasts", [])
    if caps:
        lines.append(f"### {t('capslock_enthusiasts')}")
        lines.append(_leaderboard(caps, "capslock_count", t('loud_messages'), lang))
        lines.append("")

    # Ghost editors
    editors = stats.get("ghost_editors", [])
    if editors:
        lines.append(f"### {t('editing_masters')}")
        for i, e in enumerate(editors[:5], 1):
            lines.append(f"{_medal(i)} {_mention(e['author_id'])} — {_format_percent(e['edit_ratio'])} {t('edited')} ({e['edited_count']}/{e['total_messages']})")
        lines.append("")

    # Emoji only posters
    emoji_only = stats.get("emoji_only_posters", [])
    if emoji_only:
        lines.append(f"### {t('pure_emoji_energy')}")
        lines.append(_leaderboard(emoji_only, "emoji_only_count", t('emoji_only_messages'), lang))
        lines.append("")

    # Self repliers
    self_rep = stats.get("self_repliers", [])
    if self_rep:
        lines.append(f"### {t('self_repliers')}")
        lines.append(_leaderboard(self_rep, "self_reply_count", t('additions'), lang))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CONTENT & MEDIA
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 📎 {t('content_and_media')}")
    lines.append("")

    # Attachment breakdown
    att_bd = stats.get("attachment_breakdown", {})
    if att_bd.get("total", 0) > 0:
        lines.append(f"### {t('attachment_types')}")
        lines.append(f"- 🖼️ {t('images')}: {_format_number(att_bd.get('image', 0))}")
        lines.append(f"- 🎬 {t('videos')}: {_format_number(att_bd.get('video', 0))}")
        lines.append(f"- 🎭 {t('gifs')}: {_format_number(att_bd.get('gif', 0))}")
        lines.append(f"- 📄 {t('other')}: {_format_number(att_bd.get('other', 0))}")
        lines.append(f"- **{t('total')}: {_format_number(att_bd['total'])}**")
        lines.append("")

    # Top attachment posters
    att_posters = stats.get("top_attachment_posters", [])
    if att_posters:
        lines.append(f"### {t('media_sharers')}")
        lines.append(_leaderboard(att_posters, "attachment_count", t('attachments'), lang))
        lines.append("")

    # Link sharers
    link_share = stats.get("link_sharers", [])
    if link_share:
        lines.append(f"### {t('link_sharers')}")
        lines.append(_leaderboard(link_share, "link_count", t('links'), lang))
        lines.append("")

    # Top domains
    domains = stats.get("link_domain_breakdown", [])
    if domains:
        lines.append(f"### {t('popular_domains')}")
        for d in domains[:10]:
            lines.append(f"- **{d['domain']}**: {_format_number(d['count'])}")
        lines.append("")

    # GIF posters
    gifs = stats.get("gif_posters", [])
    if gifs:
        lines.append(f"### {t('gif_enthusiasts')}")
        lines.append(_leaderboard(gifs, "gif_count", t('gifs'), lang))
        lines.append("")

    # Sticker enthusiasts
    stickers = stats.get("sticker_enthusiasts", [])
    if stickers:
        lines.append(f"### {t('sticker_lovers')}")
        lines.append(_leaderboard(stickers, "sticker_count", t('stickers'), lang))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # LANGUAGE & CONTENT
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 📖 {t('language_and_words')}")
    lines.append("")

    # Avg message length
    avg_len = stats.get("avg_message_length", {})
    if avg_len.get("global_avg"):
        lines.append(f"**{t('avg_message_length')}:** {avg_len['global_avg']:.1f} {t('words')}")
        lines.append("")

    # Most used words
    words = stats.get("most_used_words", [])
    if words:
        lines.append(f"### {t('most_frequent_words')}")
        word_list = ", ".join(f"**{w['word']}** ({_format_number(w['count'])})" for w in words[:15])
        lines.append(word_list)
        lines.append("")

    # Longest messages
    longest = stats.get("longest_messages", [])
    if longest:
        lines.append(f"### {t('longest_messages')}")
        for i, msg in enumerate(longest[:5], 1):
            msg_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['message_id']}"
            lines.append(f"{_medal(i)} {_mention(msg['author_id'])} — {msg['word_count']} {t('words')} — {msg_url}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # SPECIAL ACHIEVEMENTS
    # ═══════════════════════════════════════════════════════════════════

    # Pinned authors
    pinned = stats.get("pinned_authors", [])
    if pinned:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"## 📌 {t('pinned_hall_of_fame')}")
        lines.append("")
        lines.append(_leaderboard(pinned, "pinned_count", t('pinned'), lang))
        lines.append("")

    # Bot interactions
    bots = stats.get("bot_interactions", [])
    if bots:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"## 🤖 {t('bot_interactions')}")
        lines.append("")
        lines.append(_leaderboard(bots, "interaction_count", t('interactions'), lang))
        lines.append("")

    # Weekend warriors
    weekend = stats.get("weekend_vs_weekday", [])
    if weekend:
        weekend_warriors = [w for w in weekend if w["weekend_ratio"] > 0.4][:5]
        if weekend_warriors:
            lines.append("")
            lines.append("---")
            lines.append("")
            lines.append(f"## 🌴 {t('weekend_warriors')}")
            lines.append("")
            lines.append(f"_{t('weekend_warriors_desc')}_")
            for w in weekend_warriors:
                lines.append(f"{_mention(w['author_id'])} — {_format_percent(w['weekend_ratio'])} {t('activity_on_weekends')}")
            lines.append("")

    # Duplicate messages
    dupes = stats.get("duplicate_messages", [])
    if dupes:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"## 🔁 {t('copypasta_corner')}")
        lines.append("")
        for d in dupes[:5]:
            lines.append(f"**{t('repeated_times')} {d['count']}×** ({d['author_count']} {t('people')}):")
            lines.append(f"> {d['content_preview']}")
            lines.append("")
        lines.append("")

    # Footer
    lines.append("---")
    lines.append(f"*{t('generated_by')} • {t('timezone')}: {config['timezone']}*")

    return "\n".join(lines)
