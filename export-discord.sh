#!/bin/bash
set -euo pipefail

# Discord Chat Exporter - Server to JSON
# Usage: ./export-discord.sh <guild_id> [year]
#
# Required: DISCORD_TOKEN env var (your user token or bot token)
# Get your token: Press F12 in Discord web → Network tab → filter "api" →
#                 click any request → Headers → find "authorization" value

GUILD_ID="${1:-}"
YEAR="${2:-2024}"

if [[ -z "$GUILD_ID" ]]; then
    echo "Usage: ./export-discord.sh <guild_id> [year]"
    echo ""
    echo "Examples:"
    echo "  ./export-discord.sh 123456789012345678           # Export all time"
    echo "  ./export-discord.sh 123456789012345678 2024      # Export 2024 only"
    echo ""
    echo "Get guild ID: Enable Developer Mode in Discord settings,"
    echo "              right-click server icon → Copy Server ID"
    exit 1
fi

if [[ -z "${DISCORD_TOKEN:-}" ]]; then
    echo "Error: DISCORD_TOKEN environment variable not set"
    echo ""
    echo "Get your token:"
    echo "  1. Open Discord in browser (discord.com/app)"
    echo "  2. Press F12 → Network tab"
    echo "  3. Type anything in a channel"
    echo "  4. Filter requests by 'messages'"
    echo "  5. Click a request → Headers → find 'authorization' value"
    echo ""
    echo "Then run: export DISCORD_TOKEN='your_token_here'"
    exit 1
fi

OUTPUT_DIR="$(dirname "$0")/exports/${GUILD_ID}"
mkdir -p "$OUTPUT_DIR"

echo "Exporting guild $GUILD_ID to JSON..."
echo "Output: $OUTPUT_DIR/"

# Build date filters if year specified
DATE_ARGS=""
if [[ "$YEAR" != "all" ]]; then
    DATE_ARGS="--after ${YEAR}-01-01 --before $((YEAR + 1))-01-01"
fi

docker run --rm \
    -v "$OUTPUT_DIR:/out" \
    -e DISCORD_TOKEN="$DISCORD_TOKEN" \
    tyrrrz/discordchatexporter:stable \
    exportguild \
    -g "$GUILD_ID" \
    -t "$DISCORD_TOKEN" \
    -f Json \
    --utc \
    --include-threads All \
    --parallel 3 \
    -o "/out/" \
    $DATE_ARGS

echo ""
echo "Export complete. Files saved to: $OUTPUT_DIR/"
ls -lh "$OUTPUT_DIR"/*.json 2>/dev/null || echo "(no files yet)"
