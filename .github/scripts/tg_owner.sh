#!/usr/bin/env bash
# Prints the owner's private chat id: KRILIKD_TG_OWNER (TG_OWNER) when Telegram knows it as a
# private chat, else the creator of the KRILIKD group (TG_GROUP). A bot's own id in the secret
# made every DM fail with "bot can't send messages to the bot" (13-14.12.2026). Never prints the token.
set -uo pipefail
api="https://api.telegram.org/bot${TG_TOKEN}"
owner="${TG_OWNER:-}"
# The numeric part of the token is the bot's own id; getChat calls that a private chat too.
[ "$owner" = "${TG_TOKEN%%:*}" ] && { echo "::warning::KRILIKD_TG_OWNER holds the bot's own id; using the creator of ${TG_GROUP}." >&2; owner=""; }
if [ -n "$owner" ]; then
  type="$(curl -s --retry 3 --form-string chat_id="$owner" "$api/getChat" | jq -r '.result.type // empty' 2>/dev/null)"
  if [ "$type" != private ]; then
    echo "::warning::KRILIKD_TG_OWNER is not a private chat the bot can write to; using the creator of ${TG_GROUP}." >&2
    owner=""
  fi
fi
if [ -z "$owner" ]; then
  owner="$(curl -s --retry 3 --form-string chat_id="$TG_GROUP" "$api/getChatAdministrators" \
    | jq -r '.result[]? | select(.status == "creator") | .user.id' | head -n 1)"
fi
[ "$owner" = null ] && owner=""
printf '%s' "$owner"
