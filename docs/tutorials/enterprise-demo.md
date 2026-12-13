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
| `ai-kit version` | Compare global vs workspace versions & update |
| `ai-kit digest` | Team activity digest (`decisions`, `lessons`, `handoffs`) |
| `ai-kit secret-scan` | Scan files or `--staged` Git diff for secrets/PII |
| `ai-kit ci-check` | Full CI gate (`--strict --policy --scan-secrets`) |

## 3. 4-Minute Video Storyboard

1. **0:00–0:45 — The Problem & Enterprise Setup**: unify fragmented `.cursorrules` / `CLAUDE.md` / `.kiro/` via `ai-kit setup . --profile enterprise`.
2. **0:45–1:45 — Token Efficiency & LTM Continuity**: run `INIZIO SESSIONE` (`🦴` Caveman Mode) and browse checkpoints/conflicts in `ai-kit local-doc`.
3. **1:45–3:00 — Team Sharing & Security**: record ADR in `team-memory-mcp`, view in `ai-kit shared-doc`, demonstrate `secret_guard.py` blocking a fake `ghp_` token + `ai-kit ci-check`.
4. **3:00–4:00 — Backup Purge & Multi-Workspace Upgrades**: `ai-kit backup --reason "demo"` Web UI + `ai-kit version --scan-dir ~/projects` + `ai-kit update --scan-dir ~/projects`.
