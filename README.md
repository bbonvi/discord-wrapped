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
uv run wrapped.py exports/channel-export.json --output results/
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `EXCLUDED_AUTHOR_IDS` | Comma-separated Discord user IDs to exclude from all rankings |

Example:
```bash
export EXCLUDED_AUTHOR_IDS="123456789,987654321"
```

## Output

JSON files per category + optional HTML/image renders for sharing.

## Requirements

- Python 3.11+
- Dependencies in `requirements.txt`
