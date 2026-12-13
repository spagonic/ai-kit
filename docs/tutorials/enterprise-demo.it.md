# AI-KIT Enterprise Tutorial & Video Demo

> **Lingua:** [English](enterprise-demo.md) | Italiano

![AI-KIT Enterprise Demo](../assets/ai-kit-demo.gif)

Guida pratica end-to-end per onboarding team, uso quotidiano multi-harness e demo walkthrough che mostrano funzionalità e benefici di **AI-KIT**.

## 1. Onboarding in 60 secondi (`--profile enterprise`)

```bash
# 1. Verifica installazione globale e prerequisiti
python3 ~/.agents/skills/ai-kit/scripts/ai_kit.py doctor

# 2. Setup enterprise di un nuovo repository o migrazione da .kiro/.cursorrules
python3 ~/.agents/skills/ai-kit/scripts/ai_kit.py setup /path/to/repo --profile enterprise \
  --team-git-url "https://github.com/org/team-memory.git" \
  --team-branch team-memory --team-subdir docs
```

*(Su Windows PowerShell sostituire `~/.agents/...` con `$env:USERPROFILE\.agents\...` e `python3` con `python`.)*

Cosa viene creato automaticamente:
- `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` (regole unificate per tutti gli harness)
- `docs/` con schema ADR/Lessons/Runbook/Security/Handoffs
- `ltm/` (memoria locale persistente `stdlib-only`)
- `scripts/backup.py`, `scripts/backup_web.py`, `scripts/secret_guard.py`
- `ai-kit.policy.json` (policy di org verificabile in CI)
- `.mcp.json` e `.vscode/mcp.json` per `team-memory-mcp`

## 2. Comandi unificati `/ai-kit`

| Comando | Azione |
|---|---|
| `/ai-kit help` | Elenca tutti i comandi disponibili |
| `/ai-kit local-doc` | Apre Web UI LTM locale (`ltm_web.py`) |
| `/ai-kit shared-doc` | Apre Web UI docs condivisi su Git (`team_web.py`) |
| `/ai-kit backup` | Esegue backup (se `--reason`) e apre Web UI ricerca/purge (`backup_web.py`) |
| `/ai-kit version` | Confronta versione global vs workspace e aggiorna |
| `/ai-kit digest` | Riepilogo decisioni, lezioni e handoff del team |
| `/ai-kit secret-scan` | Scansiona file o `--staged` per segreti/PII |
| `/ai-kit ci-check` | Gate CI completo (`--strict --policy --scan-secrets`) |

## 3. Storyboard per Video Demo (4 minuti)

### Scena 1 — Il problema (0:00 - 0:45)
- Mostra un progetto con `.cursorrules`, `CLAUDE.md`, `.kiro/` disallineati e nessun contesto tra sessioni.
- Esegui `ai_kit.py setup . --profile enterprise` e mostra la migrazione automatica con backup.

### Scena 2 — Risparmio token & continuità LTM (0:45 - 1:45)
- Scrivi `INIZIO SESSIONE` in chat: mostra check versione automatico, lettura LTM/docs e risposte compatte `🦴` Caveman Mode.
- Lancia `/ai-kit local-doc` per mostrare ricerca checkpoint, conflitti e harmonize nella Web UI.

### Scena 3 — Condivisione Team & Sicurezza Enterprise (1:45 - 3:00)
- Mostra `team-memory-mcp`: registra una decisione (`team_record_decision`) e aprila con `/ai-kit shared-doc`.
- Prova a inserire un token `ghp_...` finto e mostra il blocco automatico di `secret_guard.py` + `/ai-kit ci-check`.

### Scena 4 — Backup Manager & Multi-Workspace Update (3:00 - 4:00)
- Lancia `/ai-kit backup --reason "demo"` e mostra la Web UI ricerca/purge tra backup globali e locali.
- Lancia `/ai-kit version --scan-dir ~/projects` + `/ai-kit update --scan-dir ~/projects` per mostrare l'aggiornamento centralizzato con dual-version tracking.
