# LTM Operations & Memory Format

## Recall

1. Run `python ltm/bin/ltm.py files --limit 10` and `python ltm/bin/ltm.py sessions --limit 5`.
2. For specific past work: `python ltm/bin/ltm.py search "term"` or `python ltm/bin/ltm.py checkpoints --days 3`.
3. For a specific session: `python ltm/bin/ltm.py show <session_id>`.
4. Fallback: read `ltm/runtime/active-context.json` and `ltm/runtime/last-recall.md`.
5. Optional: `git status --short` and `git log --oneline -5`.
6. Use recall to orient. Do not explore broadly if recall is sufficient.

## Checkpoints

1. Read recent events from `ltm/store/events.jsonl` (last 20 entries).
2. Prepare checkpoint JSON with `summary`, `changed_files`, `decisions`, `open_threads`, `next_actions`.
3. Run `python ltm/bin/ltm.py checkpoint --from-json <path>`.
4. Fallback: write directly to `ltm/store/checkpoints.jsonl` following the format below.
5. Regenerate: `python ltm/bin/ltm.py regenerate`.

## Caps

- `last-recall.md`: max 400 words.
- `active-context.json`: max 8KB (preferred 2KB).
- Never inject raw ledger files into context.

## Maintenance

- Health: `python ltm/bin/ltm.py health`
- Validate: `python ltm/bin/ltm.py validate`
- Repair: `python ltm/bin/ltm.py repair`
- Purge last: `python ltm/bin/ltm.py purge-last --confirm`
- Purge all: `python ltm/bin/ltm.py purge-all --confirm`
- Teardown: `python ltm/bin/ltm.py teardown --confirm`
- Selftest: `python ltm/bin/ltm.py selftest`

Read `python_cmd` from `ltm/config.json`.

---

## LTM Record Formats

### `events.jsonl`
Each line:
`{"id": "evt_NNNNNN", "ts": "ISO-8601", "type": "file_write|checkpoint|manual_note", "summary": "", "files_changed_count": N, "files_sample": ["path", ...], "branch": "string", "session_id": "sess_...", "source": "hook:agentStop|agent:checkpoint|user:manual", "git_status": "ok|unavailable|not_repo|timeout|error", "tags": [], "redacted": false}`

### `checkpoints.jsonl`
Each line:
`{"id": "chk_NNNNNN", "ts": "ISO-8601", "summary": "text", "changed_files": [], "decisions": [{"decision": "text", "rationale": "text"}], "open_threads": ["thread_id"], "next_actions": ["text"], "session_id": "sess_..."}`

### `sessions.jsonl`
Each line:
`{"session_id": "sess_...", "started_at": "ISO-8601", "ended_at": "ISO-8601", "summary": "text", "recent_files": [], "checkpoints_created": [], "unresolved_items": [], "next_recommended_action": "text"}`

### `open_threads.jsonl`
Each line:
`{"thread_id": "thread_NNNNNN", "ts_opened": "ISO-8601", "summary": "text", "status": "open|resolved", "linked_files": [], "last_touched": "ISO-8601"}`

### Secret redaction
Check for: `sk_live_`, `sk_test_`, `AKIA`, `ghp_`, `gho_`, `-----BEGIN`, `Bearer`, base64 strings 40+ chars. Replace with `[REDACTED]`.
