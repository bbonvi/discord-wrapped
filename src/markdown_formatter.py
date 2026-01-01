"""Markdown formatter for Discord Wrapped statistics (Russian)."""
from datetime import datetime


# Russian month names
MONTHS_RU = {
    1: "января", 2: "февраля", 3: "марта", 4: "апреля",
    5: "мая", 6: "июня", 7: "июля", 8: "августа",
    9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
}

WEEKDAYS_RU = {
    "Monday": "Понедельник",
    "Tuesday": "Вторник",
    "Wednesday": "Среда",
    "Thursday": "Четверг",
    "Friday": "Пятница",
    "Saturday": "Суббота",
    "Sunday": "Воскресенье",
}


def _format_date_ru(dt: datetime) -> str:
    """Format date in Russian: '15 июня 2024'."""
    return f"{dt.day} {MONTHS_RU[dt.month]} {dt.year}"


def _format_number(n: int | float) -> str:
    """Format number with thousands separators."""
    if isinstance(n, float):
        return f"{n:,.2f}".replace(",", " ").replace(".", ",")
    return f"{n:,}".replace(",", " ")


def _format_seconds(seconds: float) -> str:
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.1f} сек"
    elif seconds < 3600:
        mins = seconds / 60
        return f"{mins:.1f} мин"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} ч"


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


def _leaderboard(items: list[dict], value_key: str, value_label: str, top_n: int = 5) -> str:
    """Format a simple leaderboard with Discord mentions."""
    if not items:
        return "_Нет данных_\n"

    lines = []
    for i, item in enumerate(items[:top_n], 1):
        medal = _medal(i)
        mention = _mention(item["author_id"])
        value = _format_number(item[value_key])
        lines.append(f"{medal} {mention} — {value} {value_label}")
    return "\n".join(lines) + "\n"


def _bar_chart(data: dict, max_width: int = 12) -> str:
    """Create a simple text bar chart."""
    if not data:
        return "_Нет данных_\n"

    max_val = max(data.values()) if data.values() else 1
    lines = []
    for label, value in data.items():
        bar_len = int((value / max_val) * max_width) if max_val > 0 else 0
        bar = "▪" * bar_len
        # Translate weekday names if present
        display_label = WEEKDAYS_RU.get(label, label)
        if isinstance(display_label, str) and len(display_label) > 2:
            lines.append(f"`{display_label}` {bar} {_format_number(value)}")
        else:
            lines.append(f"`{str(label):>2}` {bar} {_format_number(value)}")
    return "\n".join(lines) + "\n"


def format_markdown(data: dict) -> str:
    """Convert stats JSON to human-readable markdown report in Russian."""
    lines = []
    stats = data["stats"]
    config = data["config"]
    guild = data["guild"]
    channel = data["channel"]

    # Header
    lines.append(f"# 📊 Discord Wrapped: {guild['name']}")
    lines.append(f"**Канал:** #{channel['name']}")
    lines.append("")

    # Summary
    dr = stats.get("date_range", {})
    if dr.get("first_message") and dr.get("last_message"):
        first = _format_date_ru(datetime.fromisoformat(dr["first_message"]))
        last = _format_date_ru(datetime.fromisoformat(dr["last_message"]))
        lines.append(f"*{first} — {last} ({dr['duration_days']} дней)*")
    lines.append("")

    # Quick stats box
    tm = stats.get("total_messages", {})
    au = stats.get("active_users", {})
    lines.append("---")
    lines.append(f"**{_format_number(tm.get('total_count', 0))}** сообщений")
    lines.append(f"**{au.get('qualified_users', 0)}** активных участников (≥{config['thresholds']['min_messages']} сообщений)")
    lines.append("---")
    lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CORE ACTIVITY
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 🏆 Самые активные участники")
    lines.append("")
    lines.append("### Отправлено сообщений")
    lines.append(_leaderboard(stats.get("top_posters", []), "count", "сообщений"))
    lines.append("")

    lines.append("### Написано слов")
    lines.append(_leaderboard(stats.get("top_chatters_by_words", []), "word_count", "слов"))
    lines.append("")

    # Streaks
    streaks = stats.get("message_streaks", [])
    if streaks:
        lines.append("### Самые длинные серии активности")
        lines.append(_leaderboard(streaks, "streak_days", "дней подряд"))
        lines.append("")

    # Peak day
    peak = stats.get("peak_day")
    if peak:
        peak_date = _format_date_ru(datetime.fromisoformat(peak["date"]))
        lines.append(f"**📅 Самый активный день:** {peak_date} — **{_format_number(peak['count'])}** сообщений")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # TEMPORAL PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## ⏰ Когда чат оживает?")
    lines.append("")

    # Active hours
    hours_data = stats.get("active_hours", {})
    if hours_data:
        lines.append("### Активность по часам")
        # Convert string keys to int, sort by hour
        sorted_hours = {int(k): v for k, v in hours_data.items()}
        sorted_hours = dict(sorted(sorted_hours.items()))
        lines.append(_bar_chart(sorted_hours))
        lines.append("")

    # Active days
    days_data = stats.get("active_days", {})
    if days_data:
        lines.append("### Активность по дням недели")
        lines.append(_bar_chart(days_data))
        lines.append("")

    # Monthly trends
    monthly = stats.get("monthly_trends", [])
    if monthly:
        lines.append("### Активность по месяцам")
        monthly_dict = {m["month"]: m["message_count"] for m in monthly}
        lines.append(_bar_chart(monthly_dict))
        lines.append("")

    # Night owls
    night_owls = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "night_owl"]
    early_birds = [u for u in stats.get("night_owls_early_birds", []) if u["category"] == "early_bird"]
    if night_owls:
        lines.append("### 🦉 Совы (пик активности с полуночи до 5 утра)")
        mentions = ", ".join(_mention(u["author_id"]) for u in night_owls[:5])
        lines.append(mentions)
        lines.append("")
    if early_birds:
        lines.append("### 🐦 Жаворонки (пик активности с 5 до 8 утра)")
        mentions = ", ".join(_mention(u["author_id"]) for u in early_birds[:5])
        lines.append(mentions)
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # EMOJI & REACTIONS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 😄 Эмодзи и реакции")
    lines.append("")

    # Top emojis
    emojis = stats.get("top_emojis_used", [])
    if emojis:
        lines.append("### Самые популярные эмодзи")
        emoji_str = " ".join(f"{_emoji(e)} ({_format_number(e['count'])})" for e in emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Reaction emojis
    react_emojis = stats.get("top_reaction_emojis", [])
    if react_emojis:
        lines.append("### Самые популярные реакции")
        emoji_str = " ".join(f"{_emoji(e)} ({_format_number(e['count'])})" for e in react_emojis[:10])
        lines.append(emoji_str)
        lines.append("")

    # Custom vs unicode
    ratio = stats.get("custom_vs_unicode_ratio", {})
    if ratio.get("total", 0) > 0:
        lines.append(f"**Кастомные эмодзи:** {_format_percent(ratio['custom_ratio'])} от всех эмодзи")
        lines.append("")

    # Reaction kings
    react_kings = stats.get("reaction_kings", [])
    if react_kings:
        lines.append("### Больше всего реакций получили")
        lines.append(_leaderboard(react_kings, "reaction_count", "реакций"))
        lines.append("")

    # Reaction givers
    react_givers = stats.get("reaction_givers", [])
    if react_givers:
        lines.append("### Щедрые на реакции")
        lines.append(_leaderboard(react_givers, "reactions_given", "реакций поставлено"))
        lines.append("")

    # Most reacted messages
    reacted_msgs = stats.get("most_reacted_messages", [])
    if reacted_msgs:
        lines.append("### Зал славы: сообщения с наибольшим числом реакций")
        for i, msg in enumerate(reacted_msgs[:5], 1):
            medal = _medal(i)
            msg_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['message_id']}"
            lines.append(f"{medal} {_mention(msg['author_id'])} ({msg['reaction_count']} реакций) — {msg_url}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # SOCIAL DYNAMICS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 💬 Социальная динамика")
    lines.append("")

    # Mutual admirers (reply pairs)
    mutual = stats.get("mutual_admirers", [])
    if mutual:
        lines.append("### Лучшие друзья (больше всего ответов друг другу)")
        for i, pair in enumerate(mutual[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} {_mention(pair['user1_id'])} ↔ {_mention(pair['user2_id'])} — {_format_number(pair['total_replies'])} ответов")
        lines.append("")

    # Reply pairs (one-directional)
    pairs = stats.get("reply_pairs", [])
    if pairs:
        lines.append("### Кто кому отвечает")
        for pair in pairs[:5]:
            lines.append(f"{_mention(pair['replier_id'])} → {_mention(pair['replied_to_id'])}: {_format_number(pair['reply_count'])} раз")
        lines.append("")

    # Reply chains
    chains = stats.get("reply_chains", [])
    if chains:
        lines.append("### Самые длинные цепочки ответов")
        for chain in chains[:5]:
            chain_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{chain['root_message_id']}"
            lines.append(f"**{chain['chain_length']}** сообщений (начал {_mention(chain['root_author_id'])}) — {chain_url}")
        lines.append("")

    # Mention magnets
    magnets = stats.get("mention_magnets", [])
    if magnets:
        lines.append("### Чаще всего упоминают")
        lines.append(_leaderboard(magnets, "mention_count", "упоминаний"))
        lines.append("")

    # Mention snipers
    snipers = stats.get("mention_snipers", [])
    if snipers:
        lines.append("### Любители тегать")
        lines.append(_leaderboard(snipers, "mention_count", "упоминаний отправлено"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # RESPONSE PATTERNS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## ⚡ Скорость реакции")
    lines.append("")

    # Fastest responders
    fast = stats.get("fastest_responders", [])
    if fast:
        lines.append("### Молниеносные ответы")
        for i, r in enumerate(fast[:5], 1):
            medal = _medal(i)
            lines.append(f"{medal} {_mention(r['author_id'])} — {_format_seconds(r['avg_response_seconds'])} в среднем ({r['reply_count']} ответов)")
        lines.append("")

    # Conversation killers
    killers = stats.get("conversation_killers", [])
    if killers:
        lines.append("### Убийцы диалога ☠️")
        lines.append("_Сообщения, после которых чат замолкал на 4+ часа_")
        lines.append(_leaderboard(killers, "kill_count", "раз"))
        lines.append("")

    # Zombie revivers
    revivers = stats.get("zombie_revivers", [])
    if revivers:
        lines.append("### Оживители чата 🧟")
        lines.append("_Первыми нарушали тишину после 4+ часов_")
        lines.append(_leaderboard(revivers, "revival_count", "раз"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # BEHAVIORAL QUIRKS
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 🎭 Особенности поведения")
    lines.append("")

    # Monologue kings
    monologue = stats.get("monologue_kings", [])
    if monologue:
        lines.append("### Мастера монолога")
        lines.append("_Самая длинная серия сообщений подряд_")
        lines.append(_leaderboard(monologue, "max_streak", "сообщений подряд"))
        lines.append("")

    # Question askers
    questions = stats.get("question_askers", [])
    if questions:
        lines.append("### Любопытные")
        lines.append(_leaderboard(questions, "question_count", "вопросов"))
        lines.append("")

    # Essay writers
    essays = stats.get("essay_writers", [])
    if essays:
        lines.append("### Писатели эссе 📝")
        lines.append("_Сообщения длиной 50+ слов_")
        lines.append(_leaderboard(essays, "essay_count", "эссе"))
        lines.append("")

    # One word responders
    one_word = stats.get("one_word_responders", [])
    if one_word:
        lines.append("### Лаконичные")
        lines.append(_leaderboard(one_word, "one_word_count", "однословных сообщений"))
        lines.append("")

    # Capslock enthusiasts
    caps = stats.get("capslock_enthusiasts", [])
    if caps:
        lines.append("### ЛЮБИТЕЛИ КАПСА")
        lines.append(_leaderboard(caps, "capslock_count", "ГРОМКИХ сообщений"))
        lines.append("")

    # Ghost editors
    editors = stats.get("ghost_editors", [])
    if editors:
        lines.append("### Мастера редактирования")
        for i, e in enumerate(editors[:5], 1):
            lines.append(f"{_medal(i)} {_mention(e['author_id'])} — {_format_percent(e['edit_ratio'])} отредактировано ({e['edited_count']}/{e['total_messages']})")
        lines.append("")

    # Emoji only posters
    emoji_only = stats.get("emoji_only_posters", [])
    if emoji_only:
        lines.append("### Чистая энергия эмодзи")
        lines.append(_leaderboard(emoji_only, "emoji_only_count", "сообщений только из эмодзи"))
        lines.append("")

    # Self repliers
    self_rep = stats.get("self_repliers", [])
    if self_rep:
        lines.append("### Дополняют свои сообщения")
        lines.append(_leaderboard(self_rep, "self_reply_count", "дополнений"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # CONTENT & MEDIA
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 📎 Контент и медиа")
    lines.append("")

    # Attachment breakdown
    att_bd = stats.get("attachment_breakdown", {})
    if att_bd.get("total", 0) > 0:
        lines.append("### Типы вложений")
        lines.append(f"- 🖼️ Изображения: {_format_number(att_bd.get('image', 0))}")
        lines.append(f"- 🎬 Видео: {_format_number(att_bd.get('video', 0))}")
        lines.append(f"- 🎭 GIF: {_format_number(att_bd.get('gif', 0))}")
        lines.append(f"- 📄 Прочее: {_format_number(att_bd.get('other', 0))}")
        lines.append(f"- **Всего: {_format_number(att_bd['total'])}**")
        lines.append("")

    # Top attachment posters
    att_posters = stats.get("top_attachment_posters", [])
    if att_posters:
        lines.append("### Любители делиться медиа")
        lines.append(_leaderboard(att_posters, "attachment_count", "вложений"))
        lines.append("")

    # Link sharers
    link_share = stats.get("link_sharers", [])
    if link_share:
        lines.append("### Распространители ссылок")
        lines.append(_leaderboard(link_share, "link_count", "ссылок"))
        lines.append("")

    # Top domains
    domains = stats.get("link_domain_breakdown", [])
    if domains:
        lines.append("### Популярные домены")
        for d in domains[:10]:
            lines.append(f"- **{d['domain']}**: {_format_number(d['count'])}")
        lines.append("")

    # GIF posters
    gifs = stats.get("gif_posters", [])
    if gifs:
        lines.append("### Гифомания")
        lines.append(_leaderboard(gifs, "gif_count", "гифок"))
        lines.append("")

    # Sticker enthusiasts
    stickers = stats.get("sticker_enthusiasts", [])
    if stickers:
        lines.append("### Любители стикеров")
        lines.append(_leaderboard(stickers, "sticker_count", "стикеров"))
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════
    # LANGUAGE & CONTENT
    # ═══════════════════════════════════════════════════════════════════
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 📖 Язык и слова")
    lines.append("")

    # Avg message length
    avg_len = stats.get("avg_message_length", {})
    if avg_len.get("global_avg"):
        lines.append(f"**Средняя длина сообщения:** {avg_len['global_avg']:.1f} слов")
        lines.append("")

    # Most used words
    words = stats.get("most_used_words", [])
    if words:
        lines.append("### Самые частые слова")
        word_list = ", ".join(f"**{w['word']}** ({_format_number(w['count'])})" for w in words[:15])
        lines.append(word_list)
        lines.append("")

    # Longest messages
    longest = stats.get("longest_messages", [])
    if longest:
        lines.append("### Самые длинные сообщения")
        for i, msg in enumerate(longest[:5], 1):
            msg_url = f"https://discord.com/channels/{guild['id']}/{channel['id']}/{msg['message_id']}"
            lines.append(f"{_medal(i)} {_mention(msg['author_id'])} — {msg['word_count']} слов — {msg_url}")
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
        lines.append("## 📌 Зал славы закреплённых сообщений")
        lines.append("")
        lines.append(_leaderboard(pinned, "pinned_count", "закреплённых"))
        lines.append("")

    # Bot interactions
    bots = stats.get("bot_interactions", [])
    if bots:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## 🤖 Общение с ботами")
        lines.append("")
        lines.append(_leaderboard(bots, "interaction_count", "взаимодействий"))
        lines.append("")

    # Weekend warriors
    weekend = stats.get("weekend_vs_weekday", [])
    if weekend:
        weekend_warriors = [w for w in weekend if w["weekend_ratio"] > 0.4][:5]
        if weekend_warriors:
            lines.append("")
            lines.append("---")
            lines.append("")
            lines.append("## 🌴 Воины выходных")
            lines.append("")
            lines.append("_Наибольшая активность в выходные_")
            for w in weekend_warriors:
                lines.append(f"{_mention(w['author_id'])} — {_format_percent(w['weekend_ratio'])} активности в выходные")
            lines.append("")

    # Duplicate messages
    dupes = stats.get("duplicate_messages", [])
    if dupes:
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## 🔁 Уголок копипасты")
        lines.append("")
        for d in dupes[:5]:
            lines.append(f"**Повторено {d['count']}×** ({d['author_count']} чел.):")
            lines.append(f"> {d['content_preview']}")
            lines.append("")
        lines.append("")

    # Footer
    lines.append("---")
    lines.append(f"*Сгенерировано Discord Wrapped • Часовой пояс: {config['timezone']}*")

    return "\n".join(lines)
