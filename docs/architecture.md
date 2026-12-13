# Architecture — AI-KIT Enterprise Core

## Goal
Standardize any repository so it is **harness-independent** (Antigravity, Claude Code, GitHub Copilot, Codex, Kiro, Cursor) and **cross-OS** (Windows, macOS, Linux), with persistent personal memory (`ltm/`), structured documentation (`docs/`), external backups (`scripts/backup.py`), observability (`scripts/ai_kit_log.py`), and live team sharing on Git (`team-memory-mcp`).

## Main Components
1. **Distributable Skill (`ai-kit/`)**:
   - `scripts/ai_kit.py`: unified CLI & chat dispatcher `/ai-kit <command>` (`install-cli`, `hooks`, OS locale auto-detect `en`/`it`).
   - `scripts/hooks_mgr.py`: installs/removes/checks cross-OS Git `pre-commit` (`secret_guard --staged`) and `pre-push` (`ci-check`) hooks.
   - `scripts/ai_kit_setup.py`: idempotent wizard & batch multi-repo setup (`--profile minimal|standard|enterprise`, `--backup-location global|local`, `--team-git-url`). Persists `ai_kit_version` and `resource_hashes` in `.ai-kit.json`.
   - `scripts/check_install.py`: verifies prerequisites, global skills, target project, `.mcp.json`, org policy (`--policy`), secrets (`--scan-secrets`), **drift detection** (`--strict`), storage telemetry, and actionable `Fix:` hints.
   - `scripts/prereq_check.py`: OS prerequisites pre-check with install hints (`winget`/`brew`/`apt`).
   - `scripts/self_update.py`: single-pass dual-version updater (global + workspace) with 12h TTL cache, wizard detection, and HTTPS `policy_url` org policy sync.
   - `resources/`: `ltm.py`, `ltm_web.py`, `backup.py`, `backup_web.py`, `secret_guard.py`, `ai_kit_log.py`, `observability_web.py`, `mcp_probe.py`, `git_credential_gh_user.py`, `ltm-operations.md`, `docs_templates/`.
2. **LTM Memory (`ltm/`)**:
   - Append-only JSONL ledgers (`ltm/store/*.jsonl`), gitignored.
   - Synthetic runtime (`last-recall.md` max ~400 words, `active-context.json` max ~8KB) to avoid context saturation.
   - Local Web UI (`ltm/bin/ltm_web.py`) + `delete`, `harmonize`, `compact`, `regenerate`.
3. **Live Team Memory (`team-memory-mcp/`)**:
   - `server.py`: `stdlib-only` stdio MCP server backed by a separate Git repo (or dedicated branch), with pre-push secret blocking (`secret_guard`) and automatic `*-conflict-*` fallback branch on rebase conflicts.
   - `team_web.py`: shared Git docs Web UI + `--digest`.
4. **Safety, Security & Observability**:
   - `scripts/backup.py` & `scripts/backup_web.py`: timestamped snapshots (`global` in `~/.ai-kit-backups/` or `local` in `.ai-kit-backup/`) before edits + Search & Purge Web UI.
   - `scripts/ai_kit_log.py` & `scripts/observability_web.py`: daily NDJSON structured logging (`~/.ai-kit-logs/ai-kit-YYYY-MM-DD.jsonl`, intra-day 10MB rotation, configurable 7d purge) + Search & Purge Web UI (`ai-kit observability`) with sticky collapsible filter sidebar.
   - `install.sh` / `install.ps1`: 1-line cross-OS installers (`curl | sh` and `irm | iex`).
   - `scripts/secret_guard.py` + `ai-kit.policy.json`: Secret/PII scanning and CI gate (`ai-kit ci-check`).
   - `tmp/` gitignored for temporary engineered scripts (no inline scripting; promote useful ones to `scripts/` at `"SESSION END"` / `"FINE SESSIONE"`).
