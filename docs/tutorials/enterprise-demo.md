# HARNKIT (formerly AI-KIT) Enterprise Tutorial & Demo

> **Language:** English | [Italiano](enterprise-demo.it.md) | [Extended Deep-Dive Guide](deep-dive.md) | [Interactive Animated Walkthrough](https://spagonic.github.io/harnkit/demo/)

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

## 2. Unified `harnkit` Commands *(legacy `/ai-kit` alias active)*

| Command | Action |
|---|---|
| `harnkit help` | List all available commands |
| `harnkit prereqs` | OS prerequisite check + install guide |
| `harnkit local-doc` | Open LTM local docs/memory Web UI (`ltm_web.py`) |
| `harnkit shared-doc` | Open Git-backed shared team docs Web UI (`team_web.py`, with Git Account filter) |
| `harnkit doc-merge` | Detect redundant, conflicting, or broken-link docs (`--shared`, `--apply`) |
| `harnkit promote` | Promote local LTM checkpoint/concept to shared `docs/` |
| `harnkit sync` | Check/sync global skills & harness wrapper provenance (`--apply`) |
| `harnkit telemetry` | Read-only harness transcript telemetry (real API tokens, tool calls, skill usage) |
| `harnkit backup` | Create backup (if `--reason`) & open Search/Purge Web UI (`backup_web.py`) |
| `harnkit version` | Show global vs workspace vs remote versions (read-only) |
| `harnkit update` | Apply updates to global skills & workspace(s) (`--scan-dir`, `--sync-policy`) |
| `harnkit observability` | Open NDJSON Logs & Telemetry Web UI (`observability_web.py`) |
| `harnkit hooks` | Install/status/uninstall Git `pre-commit` & `pre-push` hooks |
| `harnkit digest` | Team activity digest (`decisions`, `lessons`, `handoffs`) |
| `harnkit secret-scan` | Scan files or `--staged` Git diff for secrets/PII |
| `harnkit ci-check` | Full CI gate (`--strict --policy --scan-secrets`) |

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

## 4. Automated Test Report & Interactive Walkthrough

- **Interactive Animated Walkthrough (10 chapters, ~7 min):** [https://spagonic.github.io/harnkit/demo/](https://spagonic.github.io/harnkit/demo/)
- **Automated Test Report (`scripts/test_report.py`):** runs `verify_ai_kit.py`, `ltm.py selftest`, `server.py --selftest` (MCP `2024-11-05` + MCP 2.0 `2026-07-28` Level 1), and all 15 E2E/unit tests, writing `ltm/reports/test-report-latest.md` + CI `$GITHUB_STEP_SUMMARY`.
