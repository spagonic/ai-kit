# Team Memory MCP Server (`team-memory-mcp`)

Zero-dependency (`stdlib-only`) **stdio MCP** server that shares team knowledge **live on Git** without branch conflicts or dependency on IDE plugins.
Supports both **MCP `2024-11-05`** (`initialize` handshake) and **MCP 2.0 `2026-07-28`** Level-1 stateless features (`server/discover`, `_meta.protocolVersion` negotiation, and `ttlMs` caching hints on `tools/list`).

## Why a Separate Repo or Dedicated Branch

- **Separate repository** (recommended, e.g. `git@github.com:org/project-memory.git`): team memory stays completely decoupled from code development branches.
- **Dedicated branch in the same repo** (e.g. `team-memory`): single repo, isolated history.

The server clones/pulls into `~/.cache/ai-kit-team-memory/<hash>` (or `TEAM_MEMORY_LOCAL_CACHE`), never polluting your working tree.

## Exposed MCP Tools

| Tool | Purpose |
|---|---|
| `team_memory_status()` | Pulls latest from Git, verifies base files, returns ADR/lesson/handoff counts |
| `team_recall(query="", limit=10)` | Searches `decisions.md`, `lessons.md`, and `handoffs/` (returns recent if empty) |
| `team_record_decision(title, context, decision, consequences, author?, status="Accepted")` | Appends structured `ADR-NNN` + updates index + pushes (with rebase/fallback-branch retry) |
| `team_record_lesson(title, area, symptom, root_cause, workaround, author?)` | Appends structured lesson to `lessons.md` + pushes |
| `team_publish_handoff(topic, summary, changed_files=[], next_steps=[], author?)` | Writes `handoffs/YYYY-MM-DD-<author>-<topic>.md` (zero merge conflicts) + pushes |
| `team_sync_to_project_docs(project_path, dry_run=false)` | Syncs `decisions.md`, `lessons.md`, `architecture.md`, `runbook.md`, `glossary.md`, `security.md`, `handoffs/` into `<project>/docs/` |

**Built-in Security & Conflict Safety**:
- Scans all payloads via `secret_guard.py` before committing; blocks `git commit`/`git push` if secrets/PII are detected.
- If concurrent `git pull --rebase` hits a merge conflict, automatically aborts rebase and pushes to a fallback branch (`<branch>-conflict-<author>-<timestamp>`) so no work is lost.

## Configuration

Run `harnkit setup` (interactive or CLI):

```bash
harnkit setup /path/to/project --yes \
  --team-git-url "https://github.com/org/team-memory.git" \
  --team-branch main \
  --team-subdir docs \
  --team-gh-user <gh-username> \
  --team-git-email "<id>+<user>@users.noreply.github.com"
```

Verify MCP connectivity:

```bash
python team-memory-mcp/server.py --selftest
harnkit mcp-probe --project /path/to/project
```

## `.mcp.json` / `.vscode/mcp.json` Portability

`.mcp.json` and `.vscode/mcp.json` store the machine-local path to `team-memory-mcp/server.py`. On a new machine or OS, run `ai-kit setup --yes` inside the project to refresh local paths.
