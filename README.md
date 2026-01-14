# Discord Wrapped

Generate Spotify Wrapped-style statistics from Discord channel exports.

## Overview

Analyzes Discord chat export JSON (from [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter)) and produces comprehensive server activity statistics.

## Statistics

### Core Activity
- **Top Posters** — message count ranking
- **Top Chatters by Words** — verbosity ranking (total word count)
- **Most Active Hours** — hourly distribution heatmap
- **Most Active Days** — daily distribution (weekday breakdown)
- **Peak Activity Day** — single busiest calendar day
- **Message Streaks** — consecutive days active per user

### Emoji & Reactions
- **Top Emojis Used** — most frequent inline emojis
- **Top Reaction Emojis** — most used reaction emojis
- **Most Reacted Messages** — messages with highest reaction counts
- **Reaction Kings** — users who received most total reactions
- **Reaction Givers** — users who gave most reactions
- **Custom vs Unicode Emoji Ratio** — server emoji adoption

### Content Types
- **Top Attachment Posters** — image/file sharers
- **Attachment Breakdown** — image vs video vs file ratio
- **GIF Posters** — animated attachment frequency
- **Sticker Enthusiasts** — sticker usage ranking
- **Link Sharers** — users posting most links/embeds
- **Link Domain Breakdown** — YouTube, Twitter, etc. frequency
- **Pinned Message Authors** — who gets pinned most

### Behavioral Patterns
- **Emoji-Only Posters** — users who mostly post just emojis
- **One-Word Responders** — low-effort reply frequency
- **Essay Writers** — messages exceeding N words
- **Question Askers** — messages ending with `?`
- **CAPSLOCK Enthusiasts** — shouty message frequency
- **Ghost Editors** — high edit rate users
- **Late Editors** — edits long after original post
- **Monologue Kings** — most consecutive messages by same person
- **Self-Repliers** — users who reply to their own messages
- **Attachment-Only Posts** — media with no caption

### Temporal Patterns
- **Fastest Responders** — average reply latency
- **Conversation Killers** — last message before long silence
- **Zombie Revivers** — first message after long silence
- **Weekend Warriors vs Weekday Workers** — activity split
- **Night Owls vs Early Birds** — time-of-day preferences
- **Monthly Trends** — seasonal activity patterns

### Social Graph
- **Reply Pairs** — who replies to whom most
- **Reply Chains** — longest threaded conversations
- **Mention Magnets** — most mentioned users
- **Mention Snipers** — who mentions others most
- **Mutual Admirers** — bidirectional high interaction pairs
- **Ignored Messages** — zero reactions, zero replies

### Content Analysis
- **Average Message Length** — per user and global
- **Longest Messages** — wall-of-text hall of fame
- **Most Used Words/Phrases** — word frequency (filtered)
- **Duplicate Messages** — copy-paste detection

### Meta Stats
- **Bot Interactions** — who triggers bots most
- **Sticker Collectors** — unique stickers used per user
- **Total Messages** — overall channel volume
- **Active Users Count** — unique participants
- **Date Range Coverage** — export timespan

## Exporting Chat History

Use [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) to export your Discord channel:

```bash
DISCORD_TOKEN='your_token_here' docker run -it --rm \
    -v "/path/to/output:/out" \
    tyrrrz/discordchatexporter:stable \
    export \
    -c "CHANNEL_ID" \
    -t "$DISCORD_TOKEN" \
    -f Json \
    --utc \
    --after "2025-01-01" \
    --before "2026-01-01" \
    -o "/out/"
```

See [DiscordChatExporter wiki](https://github.com/Tyrrrz/DiscordChatExporter/wiki) for obtaining your token and channel IDs.

## Input Format

Expects JSON from DiscordChatExporter with structure:

```json
{
  "guild": { "id", "name", "iconUrl" },
  "channel": { "id", "name", "category", "topic" },
  "dateRange": { "after", "before" },
  "messages": [
    {
      "id", "type", "timestamp", "timestampEdited", "isPinned", "content",
      "author": { "id", "name", "nickname", "color", "isBot", "roles", "avatarUrl" },
      "attachments": [...],
      "embeds": [...],
      "stickers": [...],
      "reactions": [{ "emoji": {...}, "count", "users": [...] }],
      "mentions": [...],
      "inlineEmojis": [...]
    }
  ]
}
```

## Usage

```bash
# JSON output (default)
uv run python wrapped.py export.json -o results.json

# Markdown output (English)
uv run python wrapped.py export.json -f markdown -o results.json

# Markdown output (Russian)
uv run python wrapped.py export.json -f markdown --lang ru -o results.json

# Both JSON and Markdown
uv run python wrapped.py export.json -f both -o results.json
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `-o, --output` | Output file path | `wrapped_results.json` |
| `-f, --format` | Output format: `json`, `markdown`, `both` | `json` |
| `--lang` | Markdown language: `en`, `ru` | `en` |
| `--timezone` | Timezone for time-based stats | `Europe/Moscow` |
| `-q, --quiet` | Suppress progress output | — |

## Environment Variables

| Variable | Description |
|----------|-------------|
| `EXCLUDED_AUTHOR_IDS` | Comma-separated Discord user IDs to exclude from all rankings |

Example:
```bash
export EXCLUDED_AUTHOR_IDS="123456789,987654321"
```

## Output

- **JSON** — structured stats data for further processing
- **Markdown** — human-readable report with Discord formatting (mentions, custom emojis)

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) for dependency management
