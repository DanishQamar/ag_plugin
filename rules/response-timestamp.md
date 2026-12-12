# Rule: response-timestamp

## Description
Always include the current local timestamp at the start of every agent response.

## Guidelines
- Prefix every visible response to the user with the current local timestamp on its own line at the very top, formatted as:
  `` `[YYYY-MM-DD HH:mm:ss ±HH:MM]` ``
  *(Example: `` `[2026-12-12 22:33:02 +05:30]` ``)*
- Source the timestamp from the current turn's `ADDITIONAL_METADATA` local time without running extra shell commands, unless the user explicitly asks for an exact post-execution timestamp.
- Do not omit the timestamp even on brief acknowledgments or follow-ups.
