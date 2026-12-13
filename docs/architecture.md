# Architettura — AI-KIT Enterprise Core

## Obiettivo
Standardizzare qualsiasi repository aziendale affinché sia **harness-independent** (Antigravity, Claude Code, GitHub Copilot, Codex, Kiro, Cursor), con memoria personale persistente (`ltm/`), documentazione strutturata (`docs/`), backup automatici fuori Git (`scripts/backup.py`) e memoria condivisa di team su Git (`team-memory-mcp`).

## Componenti principali
1. **Skill distribuibile (`ai-kit/`)**:
   - `scripts/ai_kit.py`: dispatcher unificato `/ai-kit <comando>` (`install-cli` per comando globale terminale su Windows/macOS/Linux + auto-detect lingua `en`/`it`).
   - `scripts/ai_kit_setup.py`: wizard idempotente e batch multi-repo (`--profile minimal|standard|enterprise`, `--backup-location global|local`, `--team-git-url`). Persiste `ai_kit_version` e `resource_hashes` in `.ai-kit.json`.
   - `scripts/check_install.py`: verifica prerequisiti, skill globali, progetto target, `.mcp.json`, policy (`--policy`), segreti (`--scan-secrets`), **drift detection** (`--strict`) e `Fix:` azionabili.
   - `scripts/prereq_check.py`: pre-check prerequisiti OS con guida installazione (`winget`/`brew`/`apt`).
   - `scripts/self_update.py`: updater dual-version (global vs workspace) con TTL cache e wizard detection.
   - `resources/`: `ltm.py`, `ltm_web.py`, `backup.py`, `backup_web.py`, `secret_guard.py`, `mcp_probe.py`, `git_credential_gh_user.py`, `ltm-operations.md`, `docs_templates/`.
2. **Memoria LTM (`ltm/`)**:
   - Ledger JSONL append-only (`ltm/store/*.jsonl`), esclusi da Git.
   - Runtime sintetico (`last-recall.md` max 400 parole, `active-context.json` max 8KB) per evitare saturazione del contesto.
   - Web UI locale (`ltm/bin/ltm_web.py`) + comandi `delete`, `harmonize`, `compact`, `regenerate`.
3. **Live Team Memory (`team-memory-mcp/`)**:
   - `server.py`: Server MCP stdio `stdlib-only` backed da repository Git separato (o branch dedicato), con blocco segreti pre-push (`secret_guard`) e fallback su branch `*-conflict-*` in caso di conflitto rebase.
   - `team_web.py`: Web UI documentazione condivisa su Git + `--digest`.
4. **Safety & Governance**:
   - `scripts/backup.py` & `scripts/backup_web.py`: snapshot timestampati (`global` in `~/.ai-kit-backups/` o `local` in `.ai-kit-backup/`) prima di ogni modifica + Web UI ricerca/purge.
   - `scripts/secret_guard.py` + `ai-kit.policy.json`: scansione segreti/PII e gate CI (`ai-kit ci-check`).
   - `tmp/` gitignored per script temporanei ingegnerizzati (vietato scripting inline; promozione a `scripts/` a `"FINE SESSIONE"`).
