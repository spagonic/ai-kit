# Architettura — AI-KIT Enterprise Core

## Obiettivo
Standardizzare qualsiasi repository aziendale affinché sia **harness-independent** (Antigravity, Claude Code, GitHub Copilot, Codex, Kiro, Cursor), con memoria personale persistente (`ltm/`), documentazione strutturata (`docs/`), backup automatici fuori Git (`scripts/backup.py`) e memoria condivisa di team su Git (`team-memory-mcp`).

## Componenti principali
1. **Skill distribuibile (`ai-kit/`)**:
   - `scripts/ai_kit_setup.py`: wizard idempotente e batch multi-repo (`ai_kit_setup.py <repo1> <repo2> --yes`) con supporto `--team-git-url` / `AI_KIT_TEAM_GIT_URL`. Persiste `ai_kit_version` e `resource_hashes` in `.ai-kit.json`.
   - `scripts/check_install.py`: verifica prerequisiti, skill globali, progetto target, `.mcp.json` e **drift detection** (`--strict` per CI/CD).
   - `resources/`: `ltm.py`, `ltm_web.py`, `backup.py`, `ltm-operations.md`, `docs_templates/`.
2. **Memoria LTM (`ltm/`)**:
   - Ledger JSONL append-only (`ltm/store/*.jsonl`), esclusi da Git.
   - Runtime sintetico (`last-recall.md` max 400 parole, `active-context.json` max 8KB) per evitare saturazione del contesto.
   - Web UI locale (`ltm/bin/ltm_web.py`) + comandi `delete`, `harmonize`, `compact`, `regenerate`.
3. **Live Team Memory (`team-memory-mcp/`)**:
   - Server MCP stdio `stdlib-only` backed da repository Git separato (o branch dedicato), con redazione segreti automatica e retry `rebase` su push concorrenti.
4. **Safety & Governance**:
   - `scripts/backup.py`: snapshot timestampati **fuori Git** (`~/.ai-kit-backups/<progetto>-<hash>/`) prima di ogni modifica + check retention 7 giorni a `"FINE SESSIONE"`.
   - `tmp/` gitignored per script temporanei ingegnerizzati (vietato scripting inline; promozione a `scripts/` a `"FINE SESSIONE"`).
