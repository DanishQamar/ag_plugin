---
name: cleanup-gemini-brain
description: >-
  Safely preview and manually clean up old Gemini Antigravity brain artifacts
  and conversation history files older than a configurable number of days
  (default 10 days), protecting active and recent conversations. Use when the
  user asks to clean up, prune, or free space from Gemini/Antigravity brain
  or conversation history.
---

# Cleanup Gemini Brain & Conversations

Safely previews and manually deletes old Gemini Antigravity `brain/` artifact folders and/or `conversations/` history files under `~/.gemini/antigravity/` while preserving recent chats, the active session, `knowledge/`, and Antigravity state databases.

Helper script: [cleanup_gemini_brain.py](./scripts/cleanup_gemini_brain.py)

## Safety Rules

- **Always dry-run first.** Never pass `--execute` before showing the user the preview counts and sizes and receiving explicit confirmation.
- **Always protect the current conversation.** Pass `--exclude-id <current-conversation-id>` (from `<user_information>`).
- **Never touch core state or knowledge.** The script strictly targets UUID-named directories in `brain/` and UUID-named `.db`/`.pb` files in `conversations/`. It never modifies `conversation_summaries.db`, `antigravity_state.pbtxt`, `knowledge/`, `builtin/`, `plugin_data/`, `mcp/`, or active `-wal`/`-shm` sidecars.

## Manual Cleanup Steps

1. **Determine parameters:**
   - Retention window: `--days <N>` (default: `10`, minimum: `1`).
   - Scope: `--scope <brain|conversations|both>` (default: `both`).
   - Current conversation ID from `<user_information>` for `--exclude-id`.

2. **Run a dry-run preview (read-only):**
   ```bash
   python3 ~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py \
     --days 10 \
     --scope both \
     --exclude-id <current-conversation-id>
   ```

3. **Present the preview and ask for explicit approval:**
   - Report the counts and total MB to be reclaimed for `brain/` and/or `conversations/`.
   - Note any skipped items (active session, cross-directory recency guard, or external symlinks).
   - If `0` items qualify, report that nothing needs cleanup and stop.
   - Otherwise, remind the user that deletion is permanent (deleting `conversations/` removes full chat history for those older chats, though `conversation_summaries.db` entries remain untouched) and wait for explicit approval before proceeding.

4. **Execute cleanup (only after explicit user approval):**
   ```bash
   python3 ~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py \
     --days 10 \
     --scope both \
     --exclude-id <current-conversation-id> \
     --execute
   ```

5. **Verify post-cleanup state:**
   Re-run the dry-run command and check remaining disk usage:
   ```bash
   python3 ~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py \
     --days 10 --scope both --exclude-id <current-conversation-id> && \
   du -sh ~/.gemini/antigravity/brain ~/.gemini/antigravity/conversations
   ```
   Confirm `0` remaining items older than `N` days in the cleaned scope(s) and report total space reclaimed.

## Direct Terminal Usage

You can also run the script directly anytime from a terminal:

```bash
# Dry-run preview (default — deletes nothing)
~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py --days 10 --scope both

# Clean brain/ artifacts only (keep conversations/*.db chat history)
~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py --days 10 --scope brain --execute

# Clean both brain/ and conversations/ older than 14 days, excluding a specific conversation ID
~/.gemini/config/skills/cleanup-gemini-brain/scripts/cleanup_gemini_brain.py --days 14 --scope both --exclude-id <uuid> --execute
```
