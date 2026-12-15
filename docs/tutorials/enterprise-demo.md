# AI-KIT Enterprise Tutorial & Video Demo

> **Language:** English | [Italiano](enterprise-demo.it.md)

![AI-KIT Enterprise Demo](../assets/ai-kit-demo.gif)

End-to-end practical guide for team onboarding, daily multi-harness workflows, and video demo walkthroughs.

## 1. 60-Second Onboarding (`--profile enterprise`)

```bash
# 1. Check OS prerequisites and global skills
ai-kit prereqs
ai-kit doctor

# 2. Initialize a repo with enterprise policy, secret guard, LTM, docs, and team MCP
ai-kit setup /path/to/repo --profile enterprise \
  --team-git-url "https://github.com/org/team-memory.git" \
  --team-branch team-memory --team-subdir docs
```

Automatically provisioned:
- `AGENTS.md`, `CLAUDE.md`, `.claude/commands/ai-kit.md`, `.github/copilot-instructions.md`
- `docs/` (ADR, Lessons, Runbook, Security, Glossary, Handoffs)
- `ltm/` (persistent stdlib-only local memory)
- `scripts/backup.py`, `scripts/backup_web.py`, `scripts/secret_guard.py`
- `ai-kit.policy.json` (org policy enforced in CI)
- `.mcp.json` and `.vscode/mcp.json` for `team-memory-mcp`

## 2. Unified `ai-kit` Commands

| Command | Action |
|---|---|
| `ai-kit help` | List all available commands |
| `ai-kit prereqs` | OS prerequisite check + install guide |
| `ai-kit local-doc` | Open LTM local docs/memory Web UI (`ltm_web.py`) |
| `ai-kit shared-doc` | Open Git-backed shared team docs Web UI (`team_web.py`) |
| `ai-kit backup` | Create backup (if `--reason`) & open Search/Purge Web UI (`backup_web.py`) |
| `ai-kit version` | Show global vs workspace vs remote versions (read-only) |
| `ai-kit update` | Apply updates to global skills & workspace(s) (`--scan-dir`, `--sync-policy`) |
| `ai-kit observability` | Open NDJSON Logs Web UI (`observability_web.py`) |
| `ai-kit hooks` | Install/status/uninstall Git `pre-commit` & `pre-push` hooks |
| `ai-kit digest` | Team activity digest (`decisions`, `lessons`, `handoffs`) |
| `ai-kit secret-scan` | Scan files or `--staged` Git diff for secrets/PII |
| `ai-kit ci-check` | Full CI gate (`--strict --policy --scan-secrets`) |

## 3. The 4 Web UIs — What You Can Do & How

All 4 local Web UIs bind strictly to `127.0.0.1` (zero external deps) and share a sticky collapsible left filter sidebar (`☰`) with **Project** filtering:

### 1. Local LTM Explorer (`ai-kit local-doc`)
![Local LTM Explorer](../assets/ui-local-doc.png)
- **What you can do**: browse `checkpoints`, `open threads`, `sessions`, and `events`; filter by **Project** or **File/Path**; inspect `last-recall.md` & conflict detection; delete stale records or run **Harmonize** (`--keep-last`, compact events, close old threads).
- **How**:
  ```bash
  ai-kit local-doc                    # Launch Web UI & open browser
  ai-kit local-doc --port 8765        # Fixed port
  ```

### 2. Shared Team Docs (`ai-kit shared-doc`)
![Shared Team Docs](../assets/ui-shared-doc.png)
- **What you can do**: search shared Markdown docs (`decisions.md`, `architecture.md`, `lessons.md`, `handoffs/`), filter by **Project**, **Folder**, and **Git Account**, preview content with author attribution, and pull latest team commits via **Sync Git (Pull)**.
- **How**:
  ```bash
  ai-kit shared-doc                   # Launch Team Docs Web UI (with Account filter)
  ai-kit shared-doc --pull            # Pull latest Git commits before opening
  ai-kit doc-merge --shared           # Detect redundant or conflicting sections across authors
  ai-kit promote --id <chk-id>        # Promote local LTM concept to shared docs/
  ai-kit digest                       # Print recent team activity in terminal
  ```

### 3. Backup Manager (`ai-kit backup`)
![Backup Manager](../assets/ui-backup.png)
- **What you can do**: search pre-edit snapshots across `global` (`~/.ai-kit-backups/`), `local` (`.ai-kit-backup/`), and `skills-*`; filter by **Scope**, **Project**, and **Min age (days)**; inspect snapshot file lists; purge selected or `> N days` backups.
- **How**:
  ```bash
  ai-kit backup                       # Open Backup Search & Purge Web UI
  ai-kit backup --reason "pre-edit"   # Create snapshot first, then open UI
  ai-kit backup --reason "snap" --no-web  # CLI snapshot only
  ```

### 4. Observability Logs (`ai-kit observability`)
![Observability Logs](../assets/ui-observability.png)
- **What you can do**: inspect uniform daily NDJSON execution logs (`~/.ai-kit-logs/ai-kit-YYYY-MM-DD.jsonl`); filter by **Status** (`ok`/`error`/`interrupted`), **Script**, and **Project**; check file count & byte size; delete entries or purge logs older than `N` days (default `7`).
- **How**:
  ```bash
  ai-kit observability                # Open Observability Web UI (with real Harness Telemetry bar)
  ai-kit observability --purge-days 7 # CLI purge of logs older than 7 days
  ai-kit telemetry                    # CLI summary of real harness tokens, tool calls & skill usage
  ai-kit sync                         # Verify global skills & harness wrapper provenance alignment
  ```

## 4. 4-Minute Video Storyboard

1. **0:00–0:45 — The Problem & Enterprise Setup**: unify fragmented `.cursorrules` / `CLAUDE.md` / `.kiro/` via `ai-kit setup . --profile enterprise`.
2. **0:45–1:45 — Token Efficiency & LTM Continuity**: run `INIZIO SESSIONE` (`🦴` Caveman Mode) and browse checkpoints/conflicts in `ai-kit local-doc`.
3. **1:45–3:00 — Team Sharing & Security**: record ADR in `team-memory-mcp`, view in `ai-kit shared-doc`, demonstrate `secret_guard.py` blocking a fake `ghp_` token + `ai-kit ci-check`.
4. **3:00–4:00 — Backup Purge & Multi-Workspace Upgrades**: `ai-kit backup --reason "demo"` Web UI + `ai-kit version --scan-dir ~/projects` + `ai-kit update --scan-dir ~/projects`.
