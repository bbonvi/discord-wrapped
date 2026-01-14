"""Translation strings for Discord Wrapped markdown output."""
from typing import Literal

Lang = Literal["en", "ru"]

# Month names (1-indexed)
MONTHS = {
    "en": {
        1: "January", 2: "February", 3: "March", 4: "April",
        5: "May", 6: "June", 7: "July", 8: "August",
        9: "September", 10: "October", 11: "November", 12: "December",
    },
    "ru": {
        1: "января", 2: "февраля", 3: "марта", 4: "апреля",
        5: "мая", 6: "июня", 7: "июля", 8: "августа",
        9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
    },
}

# Weekday translations (key is English name from Python's strftime)
WEEKDAYS = {
    "en": {
        "Monday": "Monday",
        "Tuesday": "Tuesday",
        "Wednesday": "Wednesday",
        "Thursday": "Thursday",
        "Friday": "Friday",
        "Saturday": "Saturday",
        "Sunday": "Sunday",
    },
    "ru": {
        "Monday": "Понедельник",
        "Tuesday": "Вторник",
        "Wednesday": "Среда",
        "Thursday": "Четверг",
        "Friday": "Пятница",
        "Saturday": "Суббота",
        "Sunday": "Воскресенье",
    },
}

# Time unit abbreviations
TIME_UNITS = {
    "en": {"sec": "sec", "min": "min", "hour": "h"},
    "ru": {"sec": "сек", "min": "мин", "hour": "ч"},
}

# All other UI strings
TRANSLATIONS = {
    "en": {
        # Header
        "channel": "Channel",
        "messages": "messages",
        "active_participants": "active participants",
        "days": "days",

        # Section headers
        "most_active_members": "Most Active Members",
        "messages_sent": "Messages Sent",
        "words_written": "Words Written",
        "longest_activity_streaks": "Longest Activity Streaks",
        "days_in_a_row": "days in a row",
        "most_active_day": "Most Active Day",

        # Temporal
        "when_chat_comes_alive": "When Does the Chat Come Alive?",
        "activity_by_hour": "Activity by Hour",
        "activity_by_weekday": "Activity by Weekday",
        "activity_by_month": "Activity by Month",
        "night_owls": "Night Owls (peak activity midnight to 5am)",
        "early_birds": "Early Birds (peak activity 5am to 8am)",

        # Emoji & Reactions
        "emoji_and_reactions": "Emoji and Reactions",
        "most_popular_emojis": "Most Popular Emojis",
        "most_popular_reactions": "Most Popular Reactions",
        "custom_emojis": "Custom emojis",
        "of_all_emojis": "of all emojis",
        "most_reactions_received": "Most Reactions Received",
        "generous_reactors": "Generous Reactors",
        "reactions": "reactions",
        "reactions_given": "reactions given",
        "hall_of_fame_most_reacted": "Hall of Fame: Most Reacted Messages",

        # Social
        "social_dynamics": "Social Dynamics",
        "best_friends": "Best Friends (most replies to each other)",
        "replies": "replies",
        "who_replies_to_whom": "Who Replies to Whom",
        "times": "times",
        "longest_reply_chains": "Longest Reply Chains",
        "messages_started_by": "messages (started by",
        "most_mentioned": "Most Mentioned",
        "mentions": "mentions",
        "mention_enthusiasts": "Mention Enthusiasts",
        "mentions_sent": "mentions sent",

        # Response patterns
        "response_speed": "Response Speed",
        "lightning_fast_responders": "Lightning Fast Responders",
        "on_average": "on average",
        "conversation_killers": "Conversation Killers",
        "conversation_killers_desc": "Messages that silenced the chat for 4+ hours",
        "chat_revivers": "Chat Revivers",
        "chat_revivers_desc": "First to break silence after 4+ hours",

        # Behavioral
        "behavioral_quirks": "Behavioral Quirks",
        "monologue_masters": "Monologue Masters",
        "monologue_masters_desc": "Longest streak of consecutive messages",
        "messages_in_a_row": "messages in a row",
        "curious_ones": "The Curious Ones",
        "questions": "questions",
        "essay_writers": "Essay Writers",
        "essay_writers_desc": "Messages with 50+ words",
        "essays": "essays",
        "laconic_ones": "The Laconic Ones",
        "one_word_messages": "one-word messages",
        "capslock_enthusiasts": "CAPSLOCK ENTHUSIASTS",
        "loud_messages": "LOUD messages",
        "editing_masters": "Editing Masters",
        "edited": "edited",
        "pure_emoji_energy": "Pure Emoji Energy",
        "emoji_only_messages": "emoji-only messages",
        "self_repliers": "Self-Repliers",
        "additions": "additions",

        # Content & Media
        "content_and_media": "Content and Media",
        "attachment_types": "Attachment Types",
        "images": "Images",
        "videos": "Videos",
        "gifs": "GIFs",
        "other": "Other",
        "total": "Total",
        "media_sharers": "Media Sharers",
        "attachments": "attachments",
        "link_sharers": "Link Sharers",
        "links": "links",
        "popular_domains": "Popular Domains",
        "gif_enthusiasts": "GIF Enthusiasts",
        "sticker_lovers": "Sticker Lovers",
        "stickers": "stickers",

        # Language & Words
        "language_and_words": "Language and Words",
        "avg_message_length": "Average message length",
        "words": "words",
        "most_frequent_words": "Most Frequent Words",
        "longest_messages": "Longest Messages",

        # Special sections
        "pinned_hall_of_fame": "Pinned Messages Hall of Fame",
        "pinned": "pinned",
        "bot_interactions": "Bot Interactions",
        "interactions": "interactions",
        "weekend_warriors": "Weekend Warriors",
        "weekend_warriors_desc": "Most active on weekends",
        "activity_on_weekends": "activity on weekends",
        "copypasta_corner": "Copypasta Corner",
        "repeated_times": "Repeated",
        "people": "people",

        # Footer
        "generated_by": "Generated by Discord Wrapped",
        "timezone": "Timezone",

        # Misc
        "no_data": "No data",
    },
    "ru": {
        # Header
        "channel": "Канал",
        "messages": "сообщений",
        "active_participants": "активных участников",
        "days": "дней",

        # Section headers
        "most_active_members": "Самые активные участники",
        "messages_sent": "Отправлено сообщений",
        "words_written": "Написано слов",
        "longest_activity_streaks": "Самые длинные серии активности",
        "days_in_a_row": "дней подряд",
        "most_active_day": "Самый активный день",

        # Temporal
        "when_chat_comes_alive": "Когда чат оживает?",
        "activity_by_hour": "Активность по часам",
        "activity_by_weekday": "Активность по дням недели",
        "activity_by_month": "Активность по месяцам",
        "night_owls": "Совы (пик активности с полуночи до 5 утра)",
        "early_birds": "Жаворонки (пик активности с 5 до 8 утра)",

        # Emoji & Reactions
        "emoji_and_reactions": "Эмодзи и реакции",
        "most_popular_emojis": "Самые популярные эмодзи",
        "most_popular_reactions": "Самые популярные реакции",
        "custom_emojis": "Кастомные эмодзи",
        "of_all_emojis": "от всех эмодзи",
        "most_reactions_received": "Больше всего реакций получили",
        "generous_reactors": "Щедрые на реакции",
        "reactions": "реакций",
        "reactions_given": "реакций поставлено",
        "hall_of_fame_most_reacted": "Зал славы: сообщения с наибольшим числом реакций",

        # Social
        "social_dynamics": "Социальная динамика",
        "best_friends": "Лучшие друзья (больше всего ответов друг другу)",
        "replies": "ответов",
        "who_replies_to_whom": "Кто кому отвечает",
        "times": "раз",
        "longest_reply_chains": "Самые длинные цепочки ответов",
        "messages_started_by": "сообщений (начал",
        "most_mentioned": "Чаще всего упоминают",
        "mentions": "упоминаний",
        "mention_enthusiasts": "Любители тегать",
        "mentions_sent": "упоминаний отправлено",

        # Response patterns
        "response_speed": "Скорость реакции",
        "lightning_fast_responders": "Молниеносные ответы",
        "on_average": "в среднем",
        "conversation_killers": "Убийцы диалога",
        "conversation_killers_desc": "Сообщения, после которых чат замолкал на 4+ часа",
        "chat_revivers": "Оживители чата",
        "chat_revivers_desc": "Первыми нарушали тишину после 4+ часов",

        # Behavioral
        "behavioral_quirks": "Особенности поведения",
        "monologue_masters": "Мастера монолога",
        "monologue_masters_desc": "Самая длинная серия сообщений подряд",
        "messages_in_a_row": "сообщений подряд",
        "curious_ones": "Любопытные",
        "questions": "вопросов",
        "essay_writers": "Писатели эссе",
        "essay_writers_desc": "Сообщения длиной 50+ слов",
        "essays": "эссе",
        "laconic_ones": "Лаконичные",
        "one_word_messages": "однословных сообщений",
        "capslock_enthusiasts": "ЛЮБИТЕЛИ КАПСА",
        "loud_messages": "ГРОМКИХ сообщений",
        "editing_masters": "Мастера редактирования",
        "edited": "отредактировано",
        "pure_emoji_energy": "Чистая энергия эмодзи",
        "emoji_only_messages": "сообщений только из эмодзи",
        "self_repliers": "Дополняют свои сообщения",
        "additions": "дополнений",

        # Content & Media
        "content_and_media": "Контент и медиа",
        "attachment_types": "Типы вложений",
        "images": "Изображения",
        "videos": "Видео",
        "gifs": "GIF",
        "other": "Прочее",
        "total": "Всего",
        "media_sharers": "Любители делиться медиа",
        "attachments": "вложений",
        "link_sharers": "Распространители ссылок",
        "links": "ссылок",
        "popular_domains": "Популярные домены",
        "gif_enthusiasts": "Гифомания",
        "sticker_lovers": "Любители стикеров",
        "stickers": "стикеров",

        # Language & Words
        "language_and_words": "Язык и слова",
        "avg_message_length": "Средняя длина сообщения",
        "words": "слов",
        "most_frequent_words": "Самые частые слова",
        "longest_messages": "Самые длинные сообщения",

        # Special sections
        "pinned_hall_of_fame": "Зал славы закреплённых сообщений",
        "pinned": "закреплённых",
        "bot_interactions": "Общение с ботами",
        "interactions": "взаимодействий",
        "weekend_warriors": "Воины выходных",
        "weekend_warriors_desc": "Наибольшая активность в выходные",
        "activity_on_weekends": "активности в выходные",
        "copypasta_corner": "Уголок копипасты",
        "repeated_times": "Повторено",
        "people": "чел.",

        # Footer
        "generated_by": "Сгенерировано Discord Wrapped",
        "timezone": "Часовой пояс",

        # Misc
        "no_data": "Нет данных",
    },
}


def get_text(key: str, lang: Lang = "en") -> str:
    """Get translated text for key. Returns key if not found."""
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)


def get_month(month: int, lang: Lang = "en") -> str:
    """Get localized month name (1-indexed)."""
    return MONTHS.get(lang, MONTHS["en"]).get(month, str(month))


def get_weekday(weekday: str, lang: Lang = "en") -> str:
    """Translate weekday name. Input is English weekday name."""
    return WEEKDAYS.get(lang, WEEKDAYS["en"]).get(weekday, weekday)


def get_time_unit(unit: str, lang: Lang = "en") -> str:
    """Get localized time unit (sec/min/hour)."""
    return TIME_UNITS.get(lang, TIME_UNITS["en"]).get(unit, unit)
